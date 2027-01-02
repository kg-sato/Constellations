--!strict
-- Remotes (FROZEN CONTRACT, Wave 0): the single manifest of every remote in ReplicatedStorage.Remotes.
-- Server: Remotes.Create() once at boot (ServerBootstrap); the place carries them already (tools/studio.py sync), so that every
-- player has them from the start. Client/server code: Remotes.Get(name) (waits).
-- Signatures (master prompt 3.2). Every client -> server remote is validated by Core/RemoteValidator before use.
--
-- Client -> Server (RemoteEvent):
--   LaunchRequest(powerPct: number, timingResult: "Perfect" | "Good" | "Miss" | number signedOffset)
--   UpdateFlightTelemetry(runId: string, distanceS: number, staminaRemaining: number)   (UnreliableRemoteEvent, <= 15 Hz)
--   PickupClaim(runId: string, pickupId: string)
--   FlightEnded(runId: string, claimedS: number, reason: "Landed" | "Fallen" | "ManualReturn")
--   HubAction(action: string, payload: table?)       whitelist: Remotes.HubActions
-- Server -> Client (RemoteEvent):
--   ProfileSnapshot(snapshot: table)                  full on join, then partial deltas (keys present = changed)
--   LaunchConfirmed(runId: string, pickupSeed: number, maxSpeed: number, baseMaxS: number, hardMaxS: number, staminaSeconds: number,
--                   intro: { Intro: true, StartS: number }?, glideSeconds: number)   intro = the Day 17 intro flight, else nil;
--                   glideSeconds = the Wing Workshop glide-out after stamina 0 (its studs are already in baseMaxS)
--   LaunchRejected(reason: string)
--   PickupResult(runId: string, pickupId: string, ok: boolean, effect: table?)   effect = { Kind, Amount, NewMaxS? }
--   PetDropReveal(finalS: number, zoneId: number, rolledPets: { RolledPet }, newIndexIds: { string }, breakthroughReward: table?)
--   WorldEventUpdate(eventState: { activeEvent: string?, endsAtUnix: number, surgeZoneId: number?, surgeEndsAtUnix: number? })
--   Notify(kind: string, data: table)                 toasts: "ClosestUpgrade", "RareDrop", "Error", ...; banner: "TopSpot"
--   HubActionResult(action: string, ok: boolean, info: table?)
-- Client -> Server (RemoteFunction):
--   GetDropRates(zoneIdOrEggId: string) -> { rates: { { speciesId, rarity, chance } }, luck: number }

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Remotes = {}

export type Kind = "RemoteEvent" | "UnreliableRemoteEvent" | "RemoteFunction"

Remotes.Manifest = {
	-- client -> server
	LaunchRequest = "RemoteEvent",
	UpdateFlightTelemetry = "UnreliableRemoteEvent",
	PickupClaim = "RemoteEvent",
	FlightEnded = "RemoteEvent",
	HubAction = "RemoteEvent",
	GetDropRates = "RemoteFunction",
	-- server -> client
	ProfileSnapshot = "RemoteEvent",
	LaunchConfirmed = "RemoteEvent",
	LaunchRejected = "RemoteEvent",
	PickupResult = "RemoteEvent",
	PetDropReveal = "RemoteEvent",
	WorldEventUpdate = "RemoteEvent",
	Notify = "RemoteEvent",
	HubActionResult = "RemoteEvent",
} :: { [string]: Kind }

-- HubAction whitelist (action -> payload shape documented in docs/CONTRACTS.md).
Remotes.HubActions = {
	BuyWing = true, EquipWing = true, MergePets = true, SetPedestals = true,
	CollectSlot = true, CollectAll = true, ClaimDaily = true, ToggleAutoDelete = true,
	ClaimRestedBonus = true, ClaimIndexReward = true, BuyLevel = true,
	ClaimChest = true, ClaimPlaytime = true, GiftGate = true, UseCode = true, Ask = true, DeletePet = true, LockPet = true, PlaceBest = true, PutInPen = true, Train = true, SetFtueStep = true,
	ReturnToHub = true, PromptPurchase = true, PauseBoost = true, RequestSnapshot = true, SetSettings = true, TeleportTo = true, Flap = true,
	ChooseRescue = true, WorkshopFx = true, FrostGift = true, FrostTrade = true, FrostBuy = true, FrostSeen = true,
	Note = true, Admin = true, FrostTrail = true, AutoFly = true, AirshipCrew = true, AirshipTrip = true, AirshipOpen = true, AirshipUpgrade = true, AirshipSeen = true,
} :: { [string]: boolean }

local FOLDER = "Remotes"

-- Server only (or the place in Edit): create every remote once (idempotent).
function Remotes.Create(): Folder
	assert(RunService:IsServer() or not RunService:IsRunning(), "Remotes.Create is server-only")
	local folder = ReplicatedStorage:FindFirstChild(FOLDER) :: Folder?
	if not folder then
		local f = Instance.new("Folder")
		f.Name = FOLDER
		f.Parent = ReplicatedStorage
		folder = f
	end
	assert(folder)
	for name, kind in Remotes.Manifest do
		local existing = folder:FindFirstChild(name)
		if existing and existing.ClassName ~= kind then
			existing:Destroy()
			existing = nil
		end
		if not existing then
			local r = Instance.new(kind)
			r.Name = name
			r.Parent = folder
		end
	end
	return folder
end

function Remotes.Get(name: string): any
	assert(Remotes.Manifest[name], "Unknown remote " .. name)
	-- no time limit: the server makes them as it starts, and a join slower than a limit left the player a game without its UI
	return ReplicatedStorage:WaitForChild(FOLDER):WaitForChild(name)
end

return Remotes
