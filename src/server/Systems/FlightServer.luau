--!strict
-- FlightServer (S2, Wave 1): server authority for one flight run (docs/CONTRACTS.md sections 4, 7, 11, 11b).
-- Checks LaunchRequest (data loaded, ActiveState, pad distance, cooldown) and sets the run budget from
-- LuckMath.FlightBudget; checks every PickupClaim against the deterministic SpawnPlan and the run clock; clamps the
-- landing distance, pays the landing rewards once, rolls the landing pets and sends PetDropReveal; returns the player
-- to the hub on ReturnToHub or after the reveal time. The client flies its own character: the server never moves it
-- in flight. ActiveState: Hub -> Flying -> Landing -> Hub ("Launching" is skipped: the launch check is synchronous).
-- API (CONTRACTS 7): GetRun(player), IsFlying(player), EndRun(player, reason).
-- Wave 2 anti-cheat: the client owns its character (default network ownership, nothing here or elsewhere calls
-- SetNetworkOwner or anchors the HumanoidRootPart) and FlightClient writes HRP.CFrame every frame, so physics
-- replication moves the HRP on the server too. Claims and the landing distance are checked against that
-- server-side position (sampled at each 10 Hz telemetry packet, each claim and the landing). Paid landings (a pet roll)
-- need a plausible flight time and >= 8 s since the last one; ReturnToHub waits out the dive.
-- Fly & Save Pets (PetsConfig.RescueOffer, CONTRACTS 13): a paid landing saves no pet. PetGachaServer rolls an offer of
-- three, PetDropReveal carries its masked copy as a 7th argument, and the player rescues some with HubAction
-- "ChooseRescue". The automatic return waits for the offer to be settled (a pick, Save All 3, ReturnToHub or the
-- timeout here), then gives the reveal its time; every way a run ends settles an open offer first.
-- 2027-01-01 (owner: "instead of money"): each golden ring the server accepts adds to the run's luck (SpawnPlan.RingLuck), the player
-- attribute RunLuckX, which multiplies the landing's rolls; the attribute FlightRings counts them (WingMotion shows everybody's rings by it). The watchdog waits while the client still sends live telemetry
-- with stamina left (obstacle tumbles, slow frames).
-- 2026-12-25 (owner: "care less about being good at the minigame", "speed it up"): the budget alone decides the distance (rings,
-- clouds and the timing never do), and a launch starts just before the section it will reach (LuckMath.WarpStart).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")

local Config = ReplicatedStorage:WaitForChild("Config", 10) :: Instance
local Shared = ReplicatedStorage:WaitForChild("Shared", 10) :: Instance
local ZonesConfig = require(Config:WaitForChild("ZonesConfig", 10) :: ModuleScript) :: any
local WingsConfig = require(Config:WaitForChild("WingsConfig", 10) :: ModuleScript) :: any
local WorldConfig = require(Config:WaitForChild("WorldConfig", 10) :: ModuleScript) :: any
local EventsConfig = require(Config:WaitForChild("EventsConfig", 10) :: ModuleScript) :: any
local AirshipConfig = require(Config:WaitForChild("AirshipConfig", 10) :: ModuleScript) :: any
local ShopConfig = require(Config:WaitForChild("ShopConfig", 10) :: ModuleScript) :: any
local PetsConfig = require(Config:WaitForChild("PetsConfig", 10) :: ModuleScript) :: any
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig", 10) :: ModuleScript) :: any
local LuckMath = require(Shared:WaitForChild("LuckMath", 10) :: ModuleScript) :: any
local SectionAhead = require(script.Parent:WaitForChild("SectionAhead", 10) :: ModuleScript) :: any
local SpawnPlan = require(Shared:WaitForChild("SpawnPlan", 10) :: ModuleScript) :: any
local CorridorMath = require(Shared:WaitForChild("CorridorMath", 10) :: ModuleScript) :: any
local Remotes = require(Shared:WaitForChild("Remotes", 10) :: ModuleScript) :: any
local PreRoll = require(Shared:WaitForChild("PreRoll", 10) :: ModuleScript) :: any

local FlightServer = {}

local LAUNCH_COOLDOWN = 1.5
local PAD_SLACK = 2 -- studs on top of LaunchPadRadius: the client checks <= 18 a few frames before the server sees it
local PERFECT_WINDOW = 0.06 -- seconds from the Green band centre (signed-offset LaunchRequest form)
local GOOD_WINDOW = 0.16
local REACH_MULT = 1.15 -- CONTRACTS 11 step 5/6: s <= maxSpeed * elapsed * 1.15 + 35
local REACH_SLACK = 35
local CLAIM_AHEAD_SLACK = 40 -- a pickup further than CurrentMaxS + this cannot be reached on this run's stamina
local LANDING_REJECT_SLACK = 100 -- claimedS this far over the cap is shadow-scored (it is clamped either way)
local DIVE_SECONDS = 1.5 -- ReturnToHub is refused this long after the landing (landing farm guard)
local STREAM_SLACK = 1 -- client hand-off slack before the aerial reveal starts
local INTERCEPT_SECONDS = 0.55 -- each extra pet's mid-air intercept (CutsceneClient, DAY3_CUTSCENE_SPEC)
local REVEAL_TAIL = 4 -- CONTRACTS 11 step 7: auto-return after the longest reveal + 4 s
local MILESTONE_SECONDS = ZonesConfig.CARD_SECONDS -- the first-time section card's beat before the summary
local WATCHDOG_SLACK = 8 -- flight can run past HardMaxS / MaxSpeed by ramp, hit-stop and gate slow-mo
local TELEMETRY_STALE = 2 -- Day 21: s without a telemetry step forward before the watchdog stops waiting for the client
local WATCHDOG_CEILING = 2 -- Day 21: x the run's time budget (+ WATCHDOG_SLACK) the watchdog waits at most for a live client
local ARRIVE_WAIT = 3 -- seconds a claim waits for his body where a warp or the intro puts him at StartS: the server sees it there a moment after his own game
local TAKEOFF_LAG = 1.5 -- seconds after the launch in which the avatar may still stand on the pad for the server
local POS_LAG = 0.35 -- seconds the replicated HRP may trail the client's own flight (claims, landing cap)
local SIDE_SLACK = 8 -- studs on top of the item radius, sideways
local STEER_MAX = 146 -- FlightClient's sideways speed cap (studs/s; 110 until the Day 5 wider window): bounds the sideways lag allowance
local SIDE_SPEED_FLOOR = 30 -- studs/s; with POS_LAG an honest-flight sim showed 0 false OffPath up to 0.25 s lag
local POS_JUMP_SLACK = 100 -- a replicated position this far past the reach formula is shadow-scored
local MIN_TIME_FRAC = 0.9 -- honest flights take >= finalS / MaxSpeed (speed never exceeds MaxSpeed)
local PAID_LANDING_GAP = 8 -- seconds between landings that roll pets
local MIN_PAID_FRAC = 0.25 -- a landing rolls pets only past this share of the launch's BaseMaxS (counted from where it starts)
local TIMING_WINDOW = 20 -- launches in the Perfect-rate window
local PERFECT_SHARE = 0.8 -- more than this share of Perfect launches in a full window is shadow-scored
-- Day 17 (owner: "dont automatically spawn the player on the flying section, spawn them mid flight, give them a good pet
-- then a fast tutorial"): a new profile (ProfileManager IntroPending / IntroDone) starts in the air over Breeze Valley on
-- a short flight the server sets, not on the pad. Its first LaunchRequest (sent by FlightClient once the loading screen
-- is ready) starts it; power and timing are ignored. Its landing brings STARTER_PET instead of a roll (grantStarter).
local INTRO_START_S = 60 -- past the hub edge: the first frame is open sky
local INTRO_STAMINA = 8.4 -- seconds before the dive, about 7.5 of them in his own hands after the opening film; it ends in section 1
local INTRO_WAIT = 90 -- s after the load, longer than the loading screen's LONGEST: a client that never asks gets the pad, and the pet on its first paid landing
local STARTER_PET = PetsConfig.StarterPet -- a Legendary of section 1: strong at the start, far below what section 2 on rolls

type Run = {
	RunId: string,
	Seed: number,
	MaxSpeed: number,
	BaseMaxS: number,
	CurrentMaxS: number,
	HardMaxS: number,
	StaminaSeconds: number,
	StartClock: number,
	Claimed: { [string]: boolean },
	Start: number, -- the luck it starts with: the launch's timing (LuckMath.START_LUCK)
	Ship: number, -- times the luck of the airship's boost that waits for this flight (1 = none)
	Points: number, -- its hoops so far (SpawnPlan.RingPoints) and how many lie on its way
	RingsAhead: number,
	PickLuck: number, -- what the luck pickups added
	Pickups: number,
	PickupStardust: number,
	PickupCarry: number,
	LastTelemetryS: number,
	LastTelemetryClock: number,
	LastStamina: number,
	Timing: string,
	Power: number,
	Phase: string, -- "Flying" | "Landing"
	FinalS: number,
	ZoneId: number,
	PosS: number, -- furthest server-side (replicated HRP) corridor distance, capped by the reach formula
	LandClock: number,
	StartS: number, -- corridor distance the flight starts at (INTRO_START_S for the intro, a warp launch's own, else 0)
	Intro: boolean, -- Day 17: the first-session intro flight
	Milestone: number, -- seconds of the landing's first-time section card (0 without one): part of the reveal's time
	Rings: number, -- golden rings accepted this flight (attribute FlightRings)
	LastRing: number, -- 2026-12-25: the number of the last ring he took, how many in a row, and the longest row
	Streak: number,
	BestStreak: number,
	Auto: boolean, -- the Auto-Launch pass flies it: no streaks, and at most SpawnPlan.AUTO_LUCK
	Frost: boolean, -- 2026-12-24: launched while Boreas was here (EventsConfig.Frost): its pets roll his modifiers even if he has left
	GlideS: number, -- Wing Workshop: the glide-out's studs (glideSeconds x MaxSpeed x GLIDE_PACE), part of BaseMaxS
	GlideUntil: number?, -- os.clock() the glide-out must be over by, once the client reports stamina 0
}

local ctx: any = nil
local rng = Random.new()
local runs: { [Player]: Run } = {}
local tokens: { [Player]: number } = {}
local lastLaunch: { [Player]: number } = {}
local lastPaid: { [Player]: number } = {}
local timingHist: { [Player]: { boolean } } = {}
local sessionRuns: { [Player]: number } = {}
local introTried: { [Player]: boolean } = {} -- Day 17: one intro start per session
local charConns: { [Player]: { RBXScriptConnection } } = {}
local playerConns: { [Player]: RBXScriptConnection } = {}

local remoteConfirmed: any = nil
local remoteRejected: any = nil
local remotePickup: any = nil
local remoteReveal: any = nil

-- helpers --------------------------------------------------------------------------------------------------------

local function module(name: string): any
	return if ctx then ctx.Get(name) else nil
end

-- Calls fnName on an optional module inside pcall; nil when the module/function is missing or errors.
local function call(moduleName: string, fnName: string, ...: any): (boolean, any, any)
	local m = module(moduleName)
	local f = if m then m[fnName] else nil
	if type(f) ~= "function" then
		return false, nil, nil
	end
	local ok, a, b = pcall(f, ...)
	if not ok then
		warn("[FlightServer] " .. moduleName .. "." .. fnName .. " failed: " .. tostring(a))
		return false, nil, nil
	end
	return true, a, b
end

local function num(v: any, default: number): number
	if type(v) ~= "number" or v ~= v or v == math.huge or v == -math.huge then
		return default
	end
	return v
end

local function bump(player: Player): number
	local t = (tokens[player] or 0) + 1
	tokens[player] = t
	return t
end

local function setState(player: Player, state: string)
	if player.Parent == Players then
		player:SetAttribute("ActiveState", state)
	end
end

local function shadow(player: Player, remoteName: string, reason: string)
	local ok = call("RemoteValidator", "Reject", player, remoteName, reason)
	if not ok then
		warn("[FlightServer] " .. player.Name .. " " .. remoteName .. " rejected: " .. reason)
	end
end

local function rootPart(player: Player): BasePart?
	local char = player.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	return if hrp and hrp:IsA("BasePart") then hrp else nil
end

local function alive(player: Player): boolean
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	return hum ~= nil and hum.Health > 0
end

local function profile(player: Player): any
	local pm = module("ProfileManager")
	if pm and type(pm.GetData) == "function" then
		return pm.GetData(player)
	end
	return nil
end

local function equippedPet(data: any): any
	if type(data) ~= "table" or type(data.EquippedPets) ~= "table" or type(data.OwnedPets) ~= "table" then
		return nil
	end
	local uid = data.EquippedPets[1]
	local pet = if uid ~= nil then data.OwnedPets[uid] else nil
	return if type(pet) == "table" and type(pet.SpeciesId) == "string" then pet else nil
end

local function equipStats(data: any): any
	local pet = equippedPet(data)
	if pet then
		local ok, stats = pcall(PetsConfig.EquipStatsFor, pet.SpeciesId, pet.SizeTier, pet.MutMod)
		if ok and type(stats) == "table" then
			return stats
		end
	end
	return { StardustPct = 0, WingPowerPct = 0, SpeedPct = 0, Luck = 0 }
end

local function hasPass(player: Player, key: string): boolean
	local ok, v = call("MonetizationServer", "HasPass", player, key)
	return ok and v == true
end

-- Signed offset (seconds from the Green band centre) -> band name; same windows as FlightClient's fallback bar.
local function timingFrom(v: any): string?
	if type(v) == "string" then
		return if LuckMath.START_LUCK[v] then v else nil
	end
	if type(v) ~= "number" or v ~= v then
		return nil
	end
	local off = math.abs(math.clamp(v, -0.5, 0.5))
	if off <= PERFECT_WINDOW then
		return "Perfect"
	elseif off <= GOOD_WINDOW then
		return "Good"
	end
	return "Miss"
end

local function speedPctFor(player: Player, data: any): number
	local pct = num(equipStats(data).SpeedPct, 0)
	if type(data) == "table" then
		pct += num(data.SpeedPctBonus, 0)
	end
	return pct
end

-- Surge luck/Stardust of the landing zone only (times numbers): LuckFor(player, 0) is already inside EffectiveLuck (RecomputeLuck).
local function surgeFor(player: Player, zoneId: number): (number, number)
	local ok, luck, mult = call("EventServer", "LuckFor", player, zoneId)
	if not ok then
		return 1, 1
	end
	return math.max(1, num(luck, 1)), math.max(0, num(mult, 1))
end

-- The run's own luck as a times number, the one he sees climb in the flight (attribute RunLuckX): what the launch's timing gave, what the
-- hoops and the luck pickups added, all times the airship's boost.
local function runLuck(run: Run): number
	local x = run.Start + SpawnPlan.RingLuck(run.Points, run.RingsAhead) - 1 + run.PickLuck
	return (if run.Auto then math.min(x, SpawnPlan.AUTO_LUCK) else x) * run.Ship
end
local function showLuck(player: Player, run: Run): number
	local x = math.floor(runLuck(run) * 100 + 0.5) / 100
	player:SetAttribute("RunLuckX", x)
	return x
end

-- his training for a flight (LuckMath.Trained), from the save
local function trainedOf(data: any): number
	local w = if type(data) == "table" then data.Workshop else nil
	return if type(w) == "table" then LuckMath.Trained(math.min(num(w.WingSize, 0), num(w.TopSpeed, 0), num(w.Glide, 0)), num(data.WingPower, 0)) else 0
end

local function zoneDef(zoneId: number): any
	return ZonesConfig.Get(zoneId) or ZonesConfig.List[1]
end

-- Samples the server-side HRP (moved by the owning client, replicated here): the furthest distance.
local function sample(player: Player, run: Run): BasePart?
	local root = rootPart(player)
	if not root then
		return nil
	end
	local ps = CorridorMath.toCorridor(root.Position)
	local reach = run.StartS + run.MaxSpeed * (os.clock() - run.StartClock) * REACH_MULT + REACH_SLACK
	if ps > reach + POS_JUMP_SLACK then
		shadow(player, "UpdateFlightTelemetry", "PositionJump")
	end
	run.PosS = math.max(run.PosS, math.min(ps, reach))
	return root
end

-- run lifecycle ----------------------------------------------------------------------------------------------------

-- the corridor's clouds one sees from the hub; asked for at the landing already, so they stand when he comes home
local function streamHub(player: Player)
	task.spawn(function()
		pcall(function()
			player:RequestStreamAroundAsync(WorldConfig.ReturnPoint.Position, 5)
		end)
	end)
end

-- Drops the run and moves the character to WorldConfig.ReturnPoint; ActiveState "Hub" once it is there. A rescue offer
-- still open is settled first with the fallback's pets (ReturnToHub during the offer is its "Skip"); the run is gone
-- by then, so onRescued does not arm another return. Nothing here waits (2026-12-26: 3 seconds at most from the reveal to the
-- hub, the time line is in client Pets/WakeReveal): the island and the plots are Persistent, every client has them.
local function returnToHub(player: Player)
	runs[player] = nil
	call("PetGachaServer", "ResolveOffer", player, "Skip")
	bump(player)
	if player.Parent ~= Players then
		return
	end
	player:SetAttribute("RunLuckX", 1)
	streamHub(player)
	local char = player.Character
	if char and alive(player) then
		char:PivotTo(WorldConfig.ReturnPoint :: CFrame)
	end
	setState(player, "Hub")
end

-- Ends a run without rewards (death, leave, manual return). Keeps the character where it is. A landing that was
-- already paid keeps its pets: a rescue offer still open is settled with the fallback's.
local function forfeit(player: Player)
	if runs[player] then
		runs[player] = nil
		bump(player)
		player:SetAttribute("RunLuckX", 1)
		call("PetGachaServer", "ResolveOffer", player, "Skip")
	end
end

-- Day 3 aerial reveal: stall + freefall + catch of the rarest pet (PetsConfig RevealSeconds, from stamina 0) plus one
-- intercept per extra pet; a run with no pet still falls ~1.4 s before the wings catch air. Day 9: plus the plunge to
-- the ground (PetsConfig.RevealPlunge; 0 = the aerial reveal)
local function revealSeconds(rolled: { any }): number
	local style = PetsConfig.RevealStyle
	local key = if style == "Wake" then "WakeSeconds" else "RevealSeconds"
	local longest = if style == "Wake" then PetsConfig.Rarities.Common.WakeSeconds else 1.4
	for _, p in rolled do
		local r = if type(p) == "table" then PetsConfig.Rarities[p.Rarity] else nil
		longest = math.max(longest, if r then num(r[key], longest) else longest)
	end
	if style == "Wake" then
		return longest + (if #rolled > 1 then num(PetsConfig.Wake.Row, 0) + num(PetsConfig.Wake.RowPet, 0) * #rolled else 0)
	end
	return longest + (if style == "Aerial" then 0 else num(PetsConfig.RevealPlunge, 0)) + INTERCEPT_SECONDS * math.max(0, #rolled - 1)
end

-- Day 17 (owner: "give them a good pet"): the first landing of a new profile (the intro flight, or the first paid landing
-- when the intro never ran) brings STARTER_PET in the bag instead of a roll. IntroDone is saved in the same profile table
-- as the pet, so a profile gets it once; saves from before Day 17 load with IntroDone = true (ProfileManager).
local function grantStarter(player: Player, data: any): any
	if type(data) ~= "table" or data.IntroDone ~= false then
		return nil
	end
	local ok, pet = call("PetGachaServer", "GrantPet", player, STARTER_PET, "Normal", nil)
	if not ok or type(pet) ~= "table" then
		return nil
	end
	data.IntroDone = true
	local pm = module("ProfileManager")
	if pm then
		pm.PushSnapshot(player, { "IntroDone" }) -- marks the save dirty: the pet and the flag go out in the next save
	end
	call("AnalyticsManager", "LogFunnel", player, "FirstPet")
	local shown = table.clone(pet)
	shown.Guaranteed = true -- the reveal says GUARANTEED, never a "1 in N" that was not rolled
	return shown
end

local function land(player: Player, run: Run, claimedS: number)
	sample(player, run)
	local now = os.clock()
	local elapsed = now - run.StartClock
	local reach = run.StartS + run.MaxSpeed * elapsed * REACH_MULT + REACH_SLACK
	local posCap = run.PosS + run.MaxSpeed * POS_LAG + REACH_SLACK
	local cap = math.min(run.CurrentMaxS, reach, posCap)
	if claimedS > cap + LANDING_REJECT_SLACK then
		shadow(player, "FlightEnded", "LandingBeyondReach")
	end
	local finalS = math.clamp(claimedS, 0, math.max(0, cap))
	local zoneId = ZonesConfig.ZoneAt(finalS)
	local zone = zoneDef(zoneId)
	run.Phase = "Landing"
	run.FinalS = finalS
	run.ZoneId = zoneId
	run.LandClock = now
	streamHub(player)
	local token = bump(player)

	-- landing farm guard: a pet roll only for a plausibly long flight, at most one per 8 s
	local plausible = elapsed >= (finalS - run.StartS) / math.max(1, run.MaxSpeed) * MIN_TIME_FRAC
	if not plausible then
		shadow(player, "FlightEnded", "TooFast")
	end
	-- an instant 0-stud "landing" would otherwise farm zone-1 rolls and pity every PAID_LANDING_GAP
	if finalS - run.StartS < (run.BaseMaxS - run.StartS) * MIN_PAID_FRAC then
		plausible = false
	end
	local paid = plausible and now - (lastPaid[player] or -math.huge) >= PAID_LANDING_GAP
	if paid then
		lastPaid[player] = now
	end

	-- rewards (11b), computed once
	local data = profile(player)
	local pm = module("ProfileManager")
	local surgeLuck, surgeMult = surgeFor(player, zoneId)
	local stardustMult = surgeMult * (if hasPass(player, "DoubleStardust") then 2 else 1)
	local wingPower = 0
	-- 2026-12-19: the best before this run, so the after-fall summary knows a NEW BEST (BestDistance moves on just below)
	local prevBest = if type(data) == "table" then num(data.BestDistance, 0) else 0
	-- PenPerSec (HubServer) holds the 2x money pass already
	-- a landing that does not count (a launch alone would be a money tap) is paid only for what he flew, not for the way the warp took
	local payS = if paid then finalS else math.max(0, finalS - run.StartS)
	local sail: any = nil -- the airship's boost (AirshipServer): a flight that counts uses one
	if paid and not run.Intro then
		local okS, got = call("AirshipServer", "TakeBoost", player)
		sail = if okS and type(got) == "table" then got else nil
	end
	run.Ship = if sail then num(sail.M, 1) else 1
	local landingStardust = LuckMath.LandingPay(payS * num(zone.StardustPerStud, 0) * stardustMult, num(player:GetAttribute("PenPerSec"), 0) * surgeMult, payS, prevBest)
	local flown = showLuck(player, run)
	-- Day 14: the boosts that raised this run, listed on the rewards card like the "x2" tags in Snipe for Baddies
	local boosts = {}
	if sail then
		table.insert(boosts, { Text = "x" .. run.Ship .. " Luck", Kind = "Gold", Icon = "icon_ship_sails" })
		for _, perk in AirshipConfig.PerksIn(sail) do
			if perk.Kind ~= "Perfect" then -- that one stands there as any perfect start
				table.insert(boosts, { Text = perk.Name, Kind = "Sky", Icon = perk.Icon })
			end
		end
	end
	if stardustMult > 1 then
		table.insert(boosts, { Text = "x" .. (math.floor(stardustMult * 10 + 0.5) / 10) .. " Money", Kind = "Lime", Icon = "icon_cash" })
	end
	if run.Timing == "Perfect" then
		table.insert(boosts, { Text = "Perfect x" .. LuckMath.START_LUCK.Perfect, Kind = "Gold", Icon = "icon_luck" })
	end
	if type(data) == "table" then
		local wing = WingsConfig.List[math.clamp(math.floor(num(data.EquippedWingTier, 1)), 1, #WingsConfig.List)]
		-- some seconds of standing in the training, without its passes: those multiply the training alone
		local pet = 1 + num(equipStats(data).WingPowerPct, 0) / 100
		wingPower = math.floor(WorkshopConfig.LANDING_SECONDS * num(wing.WingPowerMult, 1) * WorkshopConfig.WindOf(num(data.BestZone, 0)).Mult * pet * payS / math.max(finalS, 1))
		if pet > 1 then
			table.insert(boosts, { Text = "+" .. math.floor((pet - 1) * 100 + 0.5) .. "% Pet", Kind = "Sky", Icon = "icon_paw" })
		end
		if pm then
			pm.AddStardust(player, landingStardust, "Gameplay", "FlightLanding")
			pm.AddWingPower(player, wingPower, "FlightLanding")
		end
		data.TotalFlights = num(data.TotalFlights, 0) + 1
		data.BestDistance = math.max(num(data.BestDistance, 0), math.floor(finalS))
		if pm then
			pm.PushSnapshot(player, { "BestDistance" })
		end
	end

	-- breakthroughs first, so a section's guarantee (Thunder Spire Rare+, Lunar Crater multi-pet) applies to this landing
	local okB, breakthrough = call("HubServer", "AwardBreakthroughs", player, zoneId)
	if not okB and type(data) == "table" and zoneId > num(data.BestZone, 0) then
		data.BestZone = zoneId
		player:SetAttribute("BestZone", zoneId)
		if pm then
			pm.PushSnapshot(player, { "BestZone" })
		end
	end
	-- Studio-only QA seam (tools/flight_full.py TEST_ROLL; IsStudio is false on live servers): ServerStorage attribute
	-- TestRoll = "SpeciesId[:SizeTier[:MutMod]],..." replaces the reveal list for this landing. Display only: the real
	-- roll below is what was saved. With PetsConfig.RescueOffer the listed pets are the offer's first candidates
	-- instead, and a rescued one is saved for real.
	local forced: { any }? = nil
	local testRoll = if RunService:IsStudio() then ServerStorage:GetAttribute("TestRoll") else nil
	if type(testRoll) == "string" and testRoll ~= "" then
		local list: { any } = {}
		for item in string.gmatch(testRoll, "[^,]+") do
			local id, size, mut = string.match(item, "^%s*([%w_]+):?([%w_]*):?([%w_]*)%s*$")
			local def = if id then PetsConfig.Get(id) else nil
			if def then
				local tier = if size and PetsConfig.Sizes[size] then size else "Normal"
				local chance: number = LuckMath.RollChance(LuckMath.GetZoneTable(zoneId, 1), id, tier, if mut and mut ~= "" then mut else "None", nil, zoneId)
				table.insert(list, {
					Chance = chance, OneIn = 1 / math.max(chance, 1e-15),
					Uid = "", SpeciesId = id, Rarity = def.Rarity, SizeTier = tier, Scale = PetsConfig.Sizes[tier].Scale,
					MutMod = if mut and mut ~= "" then mut else "None", IsNew = true, AutoDeleted = false, BagFull = false,
				})
			end
		end
		forced = list
	end
	local rolled: { any } = {}
	local newIds: { any } = {}
	local okR: boolean, r: any, n: any = false, nil, nil
	local offer: any = nil -- Fly & Save Pets: the masked rescue offer of this landing; nil = no pets to choose from
	if PetsConfig.RescueOffer then
		-- nothing is saved here: the pets are rolled into an offer and the player's pick (or the fallback) saves them.
		-- The first landing of a new profile (grantStarter's rule) gets the tutorial's offer around STARTER_PET.
		local first = (run.Intro or paid) and type(data) == "table" and data.IntroDone == false
		if first or paid then
			local okO, masked = call("PetGachaServer", "OfferLanding", player, zoneId, runLuck(run) * surgeLuck, run.RunId,
				if first then STARTER_PET else nil, forced, run.Frost, sail)
			offer = if okO and type(masked) == "table" then masked else nil
		end
	else
		local starter = if run.Intro or paid then grantStarter(player, data) else nil
		if starter then
			okR, r, n = true, { starter }, if starter.IsNew then { starter.SpeciesId } else {}
		elseif paid then
			okR, r, n = call("PetGachaServer", "RollLanding", player, zoneId, runLuck(run) * surgeLuck, nil)
		end
		if okR then
			rolled = if type(r) == "table" then r else {}
			newIds = if type(n) == "table" then n else {}
		end
		if forced then
			rolled = forced
		end
	end

	local totalStardust = landingStardust + run.PickupStardust
	local runsDone = (sessionRuns[player] or 0) + 1
	sessionRuns[player] = runsDone
	player:SetAttribute("LastRunFinalS", math.floor(finalS * 10 + 0.5) / 10)
	player:SetAttribute("LastRunZone", zoneId)
	player:SetAttribute("LastRunPickups", run.Pickups)
	player:SetAttribute("LastRunStardust", totalStardust)
	player:SetAttribute("LastRunWingPower", wingPower)
	player:SetAttribute("RunsCompleted", runsDone)
	call("AnalyticsManager", "LogCustom", player, "FlightDistance", math.floor(finalS))
	if not run.Intro then
		call("AnalyticsManager", "LogFunnel", player, "FirstOwnLanding")
	end
	setState(player, "Landing")

	if remoteReveal and player.Parent == Players then
		remoteReveal:FireClient(player, finalS, zoneId, rolled, newIds, if type(breakthrough) == "table" then breakthrough else nil, {
			Stardust = totalStardust,
			WingPower = wingPower,
			LandingStardust = landingStardust,
			PickupStardust = run.PickupStardust,
			RunLuckX = flown, -- what this flight's hoops, start, luck pickups and airship boost made of his luck
			Boosts = boosts,
			Streak = if run.BestStreak > 1 then run.BestStreak else nil,
			PrevBest = prevBest, -- 2026-12-19: the after-fall summary's NEW BEST is FinalS above this
		}, table.unpack({ offer })) -- the masked offer as a 7th argument; without one, no 7th argument at all, as before
	end

	-- the first-time section card plays before the older reveals' summary (Wake: in the hub); without its seconds here the
	-- rewards card of a breakthrough landing showed for only about 1 s before the auto-return
	local milestone = if PetsConfig.RevealStyle ~= "Wake" and type(breakthrough) == "table" and num(breakthrough.ZoneId, 0) >= 2 then MILESTONE_SECONDS else 0
	run.Milestone = milestone
	if offer then
		-- the return waits for the choice. The offer is settled by a pick, Save All 3, ReturnToHub or this timeout; each
		-- fires PetGachaServer.Resolved, and onRescued then arms the return after the reveal's time (a new token).
		task.delay(num(PetsConfig.Rescue.Seconds, 30), function()
			if tokens[player] == token and runs[player] == run and player.Parent == Players then
				call("PetGachaServer", "ResolveOffer", player, "Timeout")
				if tokens[player] == token then
					returnToHub(player) -- nothing was settled (no save data): do not keep the player in the landing
				end
			end
		end)
		return
	end
	task.delay(STREAM_SLACK + revealSeconds(rolled) + milestone + REVEAL_TAIL, function()
		if tokens[player] == token and runs[player] == run and player.Parent == Players then
			returnToHub(player)
		end
	end)
end

-- PetGachaServer.Resolved: pets of a rescue offer were saved (msg = the PetDropReveal Result). While that run is still
-- in its landing, the automatic return is armed anew, after the reveal of the pets this message saved: the first
-- result starts the clock the landing held back, a call-back gives its second reveal the same time. A result of a
-- run that is over (skip, respawn, leaving, a call-back paid from the hub) has nothing to wait for.
local function onRescued(player: Player, msg: any)
	local run = runs[player]
	if not run or run.Phase ~= "Landing" or type(msg) ~= "table" or msg.RunId ~= run.RunId then
		return
	end
	local shown: { any } = {}
	for _, slot in msg.Saved do
		table.insert(shown, msg.Pets[slot])
	end
	local token = bump(player)
	task.delay(STREAM_SLACK + revealSeconds(shown) + run.Milestone + REVEAL_TAIL, function()
		if tokens[player] == token and runs[player] == run and player.Parent == Players then
			returnToHub(player)
		end
	end)
end

-- remote handlers (RemoteValidator already did rate, count, type, finite and range; these re-check what they use) --

local function reject(player: Player, reason: string)
	player:SetAttribute("LastLaunchReject", reason) -- server-side trace for the 2-player soak (which client asked, and why it was refused)
	if remoteRejected and player.Parent == Players then
		remoteRejected:FireClient(player, reason)
	end
end

local beginRun: (Player, any, BasePart, number, number, number, number, number, string, number, boolean, number?) -> () -- below onLaunch

-- a live client is still in the air: stamina left, or its Wing Workshop glide-out not over yet
local function stillFlying(run: Run, now: number): boolean
	return run.LastStamina > 0 or now < (run.GlideUntil or 0)
end

local function onLaunch(player: Player, powerPct: any, timing: any)
	player:SetAttribute("LaunchRequests", (tonumber(player:GetAttribute("LaunchRequests")) or 0) + 1)
	if type(powerPct) ~= "number" or powerPct ~= powerPct then
		shadow(player, "LaunchRequest", "BadPower")
		return
	end
	local timingName = timingFrom(timing)
	if not timingName then
		shadow(player, "LaunchRequest", "BadTiming")
		return
	end
	local pm = module("ProfileManager")
	local data = profile(player)
	if pm and (player:GetAttribute("DataLoaded") ~= true or type(data) ~= "table") then
		reject(player, "Loading")
		return
	end
	if runs[player] or (player:GetAttribute("ActiveState") or "Hub") ~= "Hub" then
		reject(player, "Busy")
		return
	end
	local now = os.clock()
	if now - (lastLaunch[player] or -math.huge) < LAUNCH_COOLDOWN then
		reject(player, "Cooldown")
		return
	end
	local root = rootPart(player)
	if not root or not alive(player) then
		reject(player, "NoCharacter")
		return
	end
	-- Day 17: the intro flight, once a session and only while the saved IntroDone is false (no pad check, server budget)
	if player:GetAttribute("IntroPending") == true and type(data) == "table" and data.IntroDone == false and not introTried[player] then
		introTried[player] = true
		player:SetAttribute("IntroPending", false)
		lastLaunch[player] = now
		local speed = num(WingsConfig.List[1].Speed, 60)
		local baseS = INTRO_START_S + speed * INTRO_STAMINA
		beginRun(player, data, root, speed, baseS, baseS, INTRO_STAMINA, 0, "Good", 1, true)
		return
	end
	local pad = WorldConfig.Hub.LaunchPad :: Vector3
	local dx, dz = root.Position.X - pad.X, root.Position.Z - pad.Z
	if math.sqrt(dx * dx + dz * dz) > num(WorldConfig.Hub.LaunchPadRadius, 18) + PAD_SLACK then
		reject(player, "TooFar")
		return
	end
	lastLaunch[player] = now
	local okN, waiting = call("AirshipServer", "NextBoost", player)
	local sure = okN and type(waiting) == "table" and waiting.Perfect == true -- the airship's perk: a perfect start wherever he stops the bar
	if sure then
		timingName = "Perfect"
	end

	-- timing trust: shadow-score > 80 % Perfect over the last 20 launches (no gameplay change)
	local hist = timingHist[player] or {}
	timingHist[player] = hist
	table.insert(hist, timingName == "Perfect" and not sure)
	if #hist > TIMING_WINDOW then
		table.remove(hist, 1)
	end
	if #hist >= TIMING_WINDOW then
		local perfect = 0
		for _, p in hist do
			if p then
				perfect += 1
			end
		end
		if perfect > TIMING_WINDOW * PERFECT_SHARE then
			shadow(player, "LaunchRequest", "PerfectRate")
		end
	end

	local power = math.clamp(powerPct, 0.10, 1.0)
	local wingTier = math.floor(num(if type(data) == "table" then data.EquippedWingTier else player:GetAttribute("EquippedWingTier"), 1))
	-- his training counts to the last bit of Wing Power; the budget includes the glide-out
	local trained, pct = trainedOf(data), speedPctFor(player, data)
	local maxSpeed, baseMaxS, staminaSeconds, glideSeconds = LuckMath.FlightBudget(wingTier, power, trained, pct)
	-- the warp launch: over the sections he knows (SeenZone), to just before the one these wings reach
	local seen = math.max(num(player:GetAttribute("SeenZone"), 0), num(player:GetAttribute("BestZone"), 0))
	if ZonesConfig.ZoneAt(baseMaxS) > math.max(seen, 1) then -- he sees that section's film on the way, and still steers as long as ever
		maxSpeed, baseMaxS, staminaSeconds, glideSeconds = LuckMath.FlightBudget(wingTier, power, trained, pct, LuckMath.WARP_FLIGHT + LuckMath.ARRIVAL)
	end
	local from = LuckMath.WarpStart(maxSpeed, baseMaxS, seen)
	staminaSeconds -= from / maxSpeed -- a dash costs none: it is full when he comes out of it
	task.spawn(SectionAhead.Flight, player, from, baseMaxS)
	beginRun(player, data, root, maxSpeed, baseMaxS, baseMaxS, staminaSeconds, glideSeconds, timingName, power, false, from)
end

-- The run, ActiveState Flying, LaunchConfirmed and the watchdog. intro = the Day 17 intro flight: it starts at
-- INTRO_START_S, and LaunchConfirmed carries a 7th argument { Intro = true, StartS }.
-- glideSeconds = the Wing Workshop glide-out after stamina 0 (its studs are in baseMaxS): LaunchConfirmed's 8th argument.
-- from = a start of its own: a warp launch's (LuckMath.WarpStart; the 7th argument is { Warp = true, StartS } then, and the client
-- dashes him there in LuckMath.WARP_SECONDS), or the tests' runs in the middle of the sky (TestRun, FlightServer.Init).
beginRun = function(player: Player, data: any, root: BasePart, maxSpeed: number, baseMaxS: number, hardMaxS: number,
	staminaSeconds: number, glideSeconds: number, timingName: string, power: number, intro: boolean, from: number?)
	local now = os.clock()
	local startS = from or (if intro then INTRO_START_S else 0)
	local warp = not intro and startS > 0
	local run: Run = {
		RunId = HttpService:GenerateGUID(false),
		Seed = rng:NextInteger(1, 2147483646),
		MaxSpeed = maxSpeed,
		BaseMaxS = baseMaxS,
		CurrentMaxS = baseMaxS,
		HardMaxS = hardMaxS,
		StaminaSeconds = staminaSeconds,
		StartClock = now,
		Claimed = {},
		Start = LuckMath.START_LUCK[timingName] or 1,
		Ship = 1,
		Points = 0,
		RingsAhead = 0,
		PickLuck = 0,
		Pickups = 0,
		PickupStardust = 0,
		PickupCarry = 0,
		LastTelemetryS = startS,
		LastTelemetryClock = now,
		LastStamina = staminaSeconds,
		Timing = timingName,
		Power = power,
		Phase = "Flying",
		FinalS = 0,
		ZoneId = 1,
		PosS = 0,
		LandClock = 0,
		StartS = startS,
		Intro = intro,
		Milestone = 0,
		Rings = 0,
		LastRing = 0,
		Streak = 0,
		BestStreak = 0,
		Auto = player:GetAttribute("AutoFly") == true,
		Frost = EventsConfig.FrostState(os.time()).Active,
		GlideS = glideSeconds * maxSpeed * LuckMath.GLIDE_PACE,
	}
	run.RingsAhead = SpawnPlan.RingsOn(run.Seed, startS, baseMaxS - run.GlideS)
	if not intro then
		local okN, boost = call("AirshipServer", "NextBoost", player)
		run.Ship = if okN and type(boost) == "table" then num(boost.M, 1) else 1
	end
	runs[player] = run
	showLuck(player, run)
	local token = bump(player)
	call("HubServer", "WearBought", player) -- wings are never changed on a flying character
	setState(player, "Flying")
	player:SetAttribute("FlightRings", 0)
	remoteConfirmed:FireClient(player, run.RunId, run.Seed, maxSpeed, baseMaxS, hardMaxS, staminaSeconds,
		if intro then { Intro = true, StartS = startS } elseif warp then { Warp = true, StartS = startS } else nil, glideSeconds)
	call("AnalyticsManager", "LogFunnel", player, if intro then "IntroFlight" else "FirstOwnLaunch")

	-- watchdog: a client that never reports FlightEnded lands at its last plausible telemetry distance.
	-- Day 21 (owner: "the flying section ends before the stamina is gone"): a fixed delay landed live flights that ran
	-- long (obstacle tumbles at a quarter speed, frames slower than 10 fps). Now, once the budget
	-- (HardMaxS at MaxSpeed + WATCHDOG_SLACK) is up, it waits while telemetry still steps forward with stamina left, up to
	-- WATCHDOG_CEILING x the budget.
	local function watch()
		if tokens[player] ~= token or runs[player] ~= run or run.Phase ~= "Flying" or player.Parent ~= Players then
			return
		end
		local now = os.clock()
		local budget = (run.HardMaxS - run.StartS) / math.max(1, run.MaxSpeed) + (if warp then LuckMath.WARP_SECONDS + LuckMath.WARP_WAIT else 0)
		local due = run.StartClock + budget + WATCHDOG_SLACK
		local live = now - run.LastTelemetryClock < TELEMETRY_STALE and stillFlying(run, now)
		if now < due or (live and now < run.StartClock + budget * WATCHDOG_CEILING + WATCHDOG_SLACK) then
			task.delay(math.max(0.5, due - now), watch)
			return
		end
		land(player, run, run.LastTelemetryS)
	end
	task.delay((hardMaxS - startS) / math.max(1, maxSpeed) + WATCHDOG_SLACK, watch)
end

-- SeenZone = the farthest section he ever flew into: its film plays once in a save, also when he leaves before he lands
local function reached(player: Player, zoneId: number)
	local data = profile(player)
	if type(data) == "table" and zoneId > num(data.SeenZone, 0) then
		data.SeenZone = zoneId
		player:SetAttribute("SeenZone", zoneId)
		call("ProfileManager", "PushSnapshot", player, { "SeenZone" }) -- no snapshot key: it only marks the save as changed
	end
end

local function onTelemetry(player: Player, runId: any, s: any, stamina: any)
	local run = runs[player]
	if not run or run.Phase ~= "Flying" or run.RunId ~= runId or type(s) ~= "number" or s ~= s then
		return
	end
	sample(player, run) -- 10 Hz server-side position sample (clouds, landing cap)
	local now = os.clock()
	-- Day 18: the slack is at least 0.112 s of flight (what its 35 studs are at tier 6's 312 studs/s): at 812 studs/s two
	-- packets that arrive 50 ms closer together than they were sent tripped this on an honest flight
	if s - run.LastTelemetryS > run.MaxSpeed * (now - run.LastTelemetryClock) * REACH_MULT + math.max(REACH_SLACK, run.MaxSpeed * 0.112) then
		shadow(player, "UpdateFlightTelemetry", "DistanceJump")
		return
	end
	if s > run.LastTelemetryS then
		run.LastTelemetryS = math.min(s, run.CurrentMaxS)
		run.LastTelemetryClock = now
		reached(player, ZonesConfig.ZoneAt(run.LastTelemetryS))
	end
	run.LastStamina = num(stamina, run.LastStamina)
	if run.LastStamina > 0 then
		run.GlideUntil = nil -- a pickup's stamina ends the glide
	elseif run.GlideS > 0 and not run.GlideUntil then
		run.GlideUntil = now + run.GlideS / (run.MaxSpeed * LuckMath.GLIDE_PACE) + WATCHDOG_SLACK
	end
end

local function onPickup(player: Player, runId: any, pickupId: any)
	local run = runs[player]
	if type(pickupId) ~= "string" or type(runId) ~= "string" then
		return
	end
	local function fail()
		if remotePickup and player.Parent == Players then
			remotePickup:FireClient(player, runId, pickupId, false, nil)
		end
	end
	if not run or run.Phase ~= "Flying" or run.RunId ~= runId then
		fail() -- stale run (late packet after landing): no score
		return
	end
	local item = SpawnPlan.Find(run.Seed, pickupId)
	if not item or item.Kind == "Cloud" then
		shadow(player, "PickupClaim", "UnknownPickup")
		fail()
		return
	end
	if run.Claimed[pickupId] then
		fail()
		return
	end
	local elapsed = os.clock() - run.StartClock
	if item.S > run.StartS + run.MaxSpeed * elapsed * REACH_MULT + REACH_SLACK or item.S > run.CurrentMaxS + CLAIM_AHEAD_SLACK then
		shadow(player, "PickupClaim", "BeyondReach")
		fail()
		return
	end
	-- Day 18: a ring's rim counts, and how far it swings in at this speed, as on the client; 2026-12-23: and the Sky Magnet pass
	local hitR = SpawnPlan.HitRadius(item, run.MaxSpeed) + num(player:GetAttribute("CatchReach"), 0)
	-- a dash flies over all that lies before its end: none of it is on his way (2027-01-02: a cheater had 278 things of it, luck x28)
	if item.S < run.StartS - math.max(REACH_SLACK, hitR) then
		shadow(player, "PickupClaim", "BehindStart")
		fail()
		return
	end
	-- the replicated character must be at the item: along track within the lag a 0.35 s replication delay explains,
	-- sideways within radius + 8 + the same delay at the sideways speed (capped at FlightClient's steering maximum)
	local root = sample(player, run)
	local where = "no body"
	local function near(): boolean
		if not root then
			return false
		end
		local ps, pox, poy = CorridorMath.toCorridor(root.Position)
		local v = root.AssemblyLinearVelocity
		-- floor: a steering reversal inside the lag window moves the character more than its lagged speed shows
		local sideSpeed = math.clamp(Vector2.new(v:Dot(CorridorMath.RIGHT), v:Dot(CorridorMath.UP)).Magnitude, SIDE_SPEED_FLOOR, STEER_MAX)
		local along, alongMax = ps - item.S, hitR + run.MaxSpeed * POS_LAG
		local side, sideMax = Vector2.new(pox - item.Ox, poy - item.Oy).Magnitude, hitR + SIDE_SLACK + sideSpeed * POS_LAG
		where = string.format("along %.0f/%.0f side %.0f/%.0f", along, alongMax, side, sideMax)
		return math.abs(along) <= alongMax and side <= sideMax
	end
	local there: boolean
	if run.PosS < run.StartS then
		-- a dash and the intro end at StartS, and for the server his body comes there up to 0.6 s later than in his own game: the claim
		-- waits until it is there and passes the item. A body that stays on the pad has nothing
		local stop = os.clock() + ARRIVE_WAIT
		repeat
			task.wait()
			root = sample(player, run)
			there = run.PosS >= run.StartS and near()
		until there or os.clock() > stop or runs[player] ~= run or run.Phase ~= "Flying"
		if runs[player] ~= run or run.Phase ~= "Flying" or run.Claimed[pickupId] then
			fail()
			return
		end
	else
		-- a pad launch: an avatar 0.6 s late cost an honest flight of tier 12 (612 studs/s) its first rings, so for its first moments only the
		-- reach check above judges
		there = near() or root ~= nil and elapsed < TAKEOFF_LAG
	end
	if not there then
		shadow(player, "PickupClaim", string.format("OffPath %s %s at %.1f s", pickupId, where, elapsed))
		fail()
		return
	end
	run.Claimed[pickupId] = true
	run.Pickups += 1
	local effect: any = nil
	if item.Kind == "Ring" then
		-- 2027-01-01 (owner: "make it so that it gives luck multipliers for the run instead of money")
		local n = tonumber(string.sub(pickupId, 2)) or 0
		run.Streak = if run.Auto then 0 elseif n == run.LastRing + 1 then run.Streak + 1 else 1
		run.LastRing, run.BestStreak = n, math.max(run.BestStreak, run.Streak)
		run.Points += SpawnPlan.RingPoints(run.Streak)
		run.Rings += 1
		player:SetAttribute("FlightRings", run.Rings)
		effect = { Kind = "Ring", NewMaxS = run.CurrentMaxS, Luck = showLuck(player, run), Streak = run.Streak }
	elseif item.Effect == "RunLuck" then
		run.PickLuck += math.max(0, num(item.Amount, 0))
		effect = { Kind = "RunLuck", NewMaxS = run.CurrentMaxS, Luck = showLuck(player, run) }
	else
		-- "Doubles all Stardust gains" (ShopConfig DoubleStardust) covers pickups too
		local amount
		local raw = num(item.Amount, 0) * (if hasPass(player, "DoubleStardust") then 2 else 1)
		if item.Fork then
			raw = math.max(raw, SpawnPlan.FORK_PEN_SECONDS * num(player:GetAttribute("PenPerSec"), 0)) -- (the pass is in there already)
		end
		amount, run.PickupCarry = SpawnPlan.payPickup(math.max(0, raw), run.PickupCarry)
		local pm = module("ProfileManager")
		if pm and amount > 0 then
			pm.AddStardust(player, amount, "Gameplay", "Pickup_" .. tostring(item.PickupKey or item.Id))
		end
		run.PickupStardust += amount
		effect = { Kind = "Stardust", Amount = amount, NewMaxS = run.CurrentMaxS }
	end
	if remotePickup and player.Parent == Players then
		remotePickup:FireClient(player, runId, pickupId, true, effect)
	end
end

local function onEnded(player: Player, runId: any, claimedS: any, reason: any)
	local run = runs[player]
	if not run or run.Phase ~= "Flying" or run.RunId ~= runId or type(claimedS) ~= "number" or claimedS ~= claimedS then
		return
	end
	if reason == "ManualReturn" then
		returnToHub(player) -- no rewards, straight back
		return
	end
	land(player, run, claimedS) -- "Landed" and "Fallen" both pay for the distance reached
end

-- HubAction "ReturnToHub": from Landing (normal) or Flying (forfeits the run).
local function onReturnToHub(player: Player, _payload: any): (boolean, any)
	local run = runs[player]
	local state = player:GetAttribute("ActiveState") or "Hub"
	if not run and state == "Hub" then
		return true, { AlreadyInHub = true } -- auto-return already ran; no error toast
	end
	if run and run.Phase == "Landing" and os.clock() - run.LandClock < DIVE_SECONDS then
		return false, { reason = "StillLanding" } -- the dive is not over yet (landing farm guard)
	end
	returnToHub(player)
	return true, nil
end

-- HubAction "AutoFly" { On } (2026-12-25): the switch of the Auto-Launch pass on the launch screen. FlightClient does the flying; the
-- attribute tells the next runs that they earn no streaks and little luck.
local function onAutoFly(player: Player, payload: any): (boolean, any)
	local on = type(payload) == "table" and payload.On == true
	if on and not hasPass(player, "AutoLaunch") then
		return false, { reason = "You need the Auto-Launch pass" }
	end
	player:SetAttribute("AutoFly", on)
	return true, { On = on }
end

-- HubAction "ChooseRescue" { RunId, Slots }: the pets the player saves from this landing's rescue offer. Only a run in
-- its landing has one; PetGachaServer.Choose checks the payload against it (the run id, 1..MaxPicks different slots)
-- and saves them, which answers through PetDropReveal as well (Phase "Result").
local function onChooseRescue(player: Player, payload: any): (boolean, any)
	local run = runs[player]
	if not run or run.Phase ~= "Landing" then
		return false, { reason = "Too late" } -- no landing, so no offer: it timed out or was answered already
	end
	local ok, picked, info = call("PetGachaServer", "Choose", player, payload)
	if not ok then
		return false, { reason = "Something went wrong, try again" }
	end
	return picked == true, info
end

-- character / player lifecycle -------------------------------------------------------------------------------------

local function dropConns(player: Player)
	local list = charConns[player]
	if list then
		for _, c in list do
			c:Disconnect()
		end
	end
	charConns[player] = nil
end

local function onCharacter(player: Player, char: Model)
	dropConns(player)
	if runs[player] then
		forfeit(player) -- respawned mid-run
	end
	if player:GetAttribute("ActiveState") ~= "Hub" then
		setState(player, "Hub")
	end
	local hum = char:WaitForChild("Humanoid", 10)
	if not hum or not hum:IsA("Humanoid") or player.Character ~= char then
		return
	end
	charConns[player] = {
		hum.Died:Connect(function()
			if runs[player] then
				forfeit(player)
			end
			setState(player, "Hub")
		end),
	}
end

local function onPlayerAdded(player: Player)
	if playerConns[player] then
		return -- Init's loop and PlayerAdded can both see the same player
	end
	playerConns[player] = player.CharacterAdded:Connect(function(char: Model)
		onCharacter(player, char)
	end)
	if player.Character then
		task.spawn(onCharacter, player, player.Character)
	end
end

local function onPlayerRemoving(player: Player)
	dropConns(player)
	local pc = playerConns[player]
	if pc then
		pc:Disconnect()
	end
	playerConns[player] = nil
	runs[player] = nil
	tokens[player] = nil
	lastLaunch[player] = nil
	lastPaid[player] = nil
	timingHist[player] = nil
	sessionRuns[player] = nil
	introTried[player] = nil
end

-- public API (CONTRACTS 7) ------------------------------------------------------------------------------------------

function FlightServer.GetRun(player: Player): any
	return runs[player]
end

function FlightServer.IsFlying(player: Player): boolean
	local run = runs[player]
	return run ~= nil and run.Phase == "Flying"
end

-- reason "Landed"/"Fallen": land at the last plausible telemetry distance; anything else: forfeit and go home.
function FlightServer.EndRun(player: Player, reason: string)
	local run = runs[player]
	if not run then
		return
	end
	if run.Phase == "Flying" and (reason == "Landed" or reason == "Fallen") then
		land(player, run, run.LastTelemetryS)
	else
		returnToHub(player)
	end
end

-- module ------------------------------------------------------------------------------------------------------------

local function bindRemote(name: string, handler: (Player, ...any) -> ())
	local rv = module("RemoteValidator")
	if rv and type(rv.Bind) == "function" then
		local ok, err = pcall(rv.Bind, name, handler)
		if ok then
			return
		end
		warn("[FlightServer] RemoteValidator.Bind " .. name .. " failed: " .. tostring(err))
	end
	-- fallback: handlers re-check every argument type themselves
	Remotes.Get(name).OnServerEvent:Connect(function(player: Player, ...: any)
		local ok, err = pcall(handler, player, ...)
		if not ok then
			warn("[FlightServer] " .. name .. " handler error: " .. tostring(err))
		end
	end)
end

function FlightServer.Init(c: any)
	ctx = c
	remoteConfirmed = Remotes.Get("LaunchConfirmed")
	remoteRejected = Remotes.Get("LaunchRejected")
	remotePickup = Remotes.Get("PickupResult")
	remoteReveal = Remotes.Get("PetDropReveal")

	bindRemote("LaunchRequest", onLaunch)
	bindRemote("UpdateFlightTelemetry", onTelemetry)
	bindRemote("PickupClaim", onPickup)
	bindRemote("FlightEnded", onEnded)

	local own: { [string]: (Player, any) -> (boolean, any) } = { ReturnToHub = onReturnToHub, ChooseRescue = onChooseRescue, AutoFly = onAutoFly }
	local hub = module("HubServer")
	if hub and type(hub.RegisterAction) == "function" then
		for name, handler in own do
			hub.RegisterAction(name, handler)
		end
	else
		-- no HubServer: answer FlightServer's own actions only (the others belong to HubServer)
		local result = Remotes.Get("HubActionResult")
		Remotes.Get("HubAction").OnServerEvent:Connect(function(player: Player, action: any, payload: any)
			local handler = if type(action) == "string" then own[action] else nil
			if handler then
				local ok, info = handler(player, payload)
				result:FireClient(player, action, ok, info)
			end
		end)
	end
	local gacha = module("PetGachaServer")
	if gacha and gacha.Resolved then
		gacha.Resolved:Connect(onRescued)
	end

	Players.PlayerAdded:Connect(onPlayerAdded)
	Players.PlayerRemoving:Connect(onPlayerRemoving)
	for _, p in Players:GetPlayers() do
		onPlayerAdded(p)
	end
	-- the sections his wings reach load while he stands in the hub: from where his best launch would set him down to where it ends
	SectionAhead.Start(function(player: Player): (number?, number?, boolean?)
		local data = profile(player)
		if player:GetAttribute("DataLoaded") ~= true or type(data) ~= "table" then
			return nil, nil
		end
		local maxSpeed, baseMaxS = LuckMath.FlightBudget(math.floor(num(data.EquippedWingTier, 1)), 1, trainedOf(data), speedPctFor(player, data))
		local seen = math.max(num(player:GetAttribute("SeenZone"), 0), num(player:GetAttribute("BestZone"), 0))
		return LuckMath.WarpStart(maxSpeed, baseMaxS, seen), baseMaxS, type(data.Settings) == "table" and data.Settings.LowEffects == true
	end)
	-- Studio-only QA seam (tools/film_lab.py's land cases; IsStudio is false on live servers): ServerStorage attribute TestRun =
	-- "<studs>:<speed>:<seconds>" sets the first player off in the middle of the sky as the intro flight does, "" brings the player home
	if RunService:IsStudio() then
		ServerStorage:GetAttributeChangedSignal("TestRun"):Connect(function()
			local player = Players:GetPlayers()[1]
			local data, root = if player then profile(player) else nil, if player then rootPart(player) else nil
			local studs, speed, seconds = string.match(tostring(ServerStorage:GetAttribute("TestRun")), "^(%d+):(%d+):(%d+)$")
			if studs and data and root then
				local s0, v, t = tonumber(studs) :: number, tonumber(speed) :: number, tonumber(seconds) :: number
				local far = math.min(s0 + v * t, ZonesConfig.CORRIDOR_LENGTH)
				beginRun(player, data, root, v, far, far, t, 0, "Good", 1, true, s0)
			elseif player then
				returnToHub(player)
			end
		end)
	end
	-- Day 17: a client that never asks for its intro flight (no FlightClient) gets the pad after INTRO_WAIT
	local pm = module("ProfileManager")
	if pm and pm.Loaded then
		pm.Loaded:Connect(function(player: Player, _data: any)
			task.spawn(function()
				PreRoll.Wait(player)
				task.wait(INTRO_WAIT)
				if player.Parent == Players and player:GetAttribute("IntroPending") == true then
					player:SetAttribute("IntroPending", false)
				end
			end)
		end)
	end
end

return FlightServer
