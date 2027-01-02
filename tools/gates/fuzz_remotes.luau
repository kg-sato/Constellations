--!nocheck
-- fuzz_remotes (coordinator gate, M4, run in the CLIENT datamodel during Play): fires every client -> server remote with
-- hostile payloads (NaN, +-inf, huge negatives, oversized strings, deep tables, Instances, wrong types, unknown actions)
-- plus a 300-call HubAction spam burst, then compares the economy attributes before and after. Returns "FUZZ <json>".
-- A pass needs: no currency/pet gain, the player still in game; then the coordinator reads the server console for
-- script errors (there must be none) and ShadowScore (rises on rejects, which is expected).
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")
local p = Players.LocalPlayer
local R = RS:WaitForChild("Remotes", 10)
local KEYS = { "Stardust", "WingPower", "PetCount", "WingTier", "RunsCompleted", "BestZone", "GodLuck" }

local function snap()
	local t = {}
	for _, k in KEYS do
		t[k] = p:GetAttribute(k)
	end
	local board = string.split(p:GetAttribute("BoardOwn") or "", ",") -- his numbers on the boards in the hub; cash grows with the pen
	t.Rarest, t.Power, t.VIP = tonumber(board[3]) or 0, tonumber(board[5]) or 0, if p:GetAttribute("VIP") then 1 else 0
	return t
end

local nan = 0 / 0
local big = string.rep("A", 200000)
local deep = {}
local cur = deep
for _ = 1, 60 do
	cur.x = {}
	cur = cur.x
end
local BAD = { nan, math.huge, -math.huge, -1e18, 1e18, 0, -1, "", big, "Perfect\0", deep, { 1, 2, 3 }, workspace,
	Vector3.new(nan, 0, 0), CFrame.new(), true, false, { Step = nan }, { Step = 1e9 }, { Uid = big }, { Tier = -5 },
	{ Tier = 7 }, { Slot = nan, Uid = "p0" }, { Uids = { "p0", "p0", "p0" } }, { Target = p.UserId }, { Key = "VIP" },
	-- Day 19: Flap takes no payload; one that passes the validator and claims a stamp, a count and both Gusts must buy nothing
	{ T = 1e15, Count = 999, Streak = 999, Gauge = 14, Mega = true, Jackpot = true },
	-- Frostfall: a new player cannot pay for any of these, whatever price they name
	{ Id = "Olympus", Price = 0 }, { Id = "Mammoth", Price = -1 }, { Id = "Leopard" }, { Id = "Frozen" }, { Id = "Freeze", Uid = "p0" }, { Id = "Trail" },
	{ Id = "Money" }, { Id = "Training" }, { Id = "Luck" }, { Id = "SaveAll" },
	-- no code, one that is too long, one with what no code has in it
	{ Code = "NOTACODE" }, { Code = big }, { Code = "RELEASE'; --" }, { Code = nan }, { Notify = true } }

-- take the legitimate free rewards first so the before/after diff only shows exploit gains
for _, act in { "ClaimPlaytime", "ClaimDaily", "CollectAll", "ClaimRestedBonus", "ClaimIndexReward", "FrostGift", "PlaceBest" } do
	R.HubAction:FireServer(act, {})
end
task.wait(2)
local before, t0 = snap(), os.clock()
local fired, errors = 0, {}
local function fire(remote, ...)
	local args = table.pack(...)
	local ok, e = pcall(function()
		if remote:IsA("RemoteFunction") then
			task.spawn(function()
				pcall(remote.InvokeServer, remote, table.unpack(args, 1, args.n))
			end)
		else
			remote:FireServer(table.unpack(args, 1, args.n))
		end
	end)
	fired += 1
	if not ok then
		table.insert(errors, tostring(e):sub(1, 80)) -- client-side send errors (e.g. payload too large) are fine
	end
end

local launch, tele, pick, ended, hub, rates =
	R.LaunchRequest, R.UpdateFlightTelemetry, R.PickupClaim, R.FlightEnded, R.HubAction, R.GetDropRates
for _, a in BAD do
	for _, b in BAD do
		fire(launch, a, b)
	end
	fire(tele, a, a, a)
	fire(pick, a, a)
	fire(ended, a, a, a)
	fire(ended, "run", 1e9, "Landed")
	fire(rates, a)
	fire(hub, a, a)
	fire(hub, "NotAnAction", a)
	task.wait()
end
local actions = { "Flap", "BuyWing", "EquipWing", "MergePets", "SetPedestals", "CollectSlot",
	"CollectAll", "ClaimDaily", "ToggleAutoDelete", "ClaimRestedBonus",
	"ClaimIndexReward", "BuyLevel", "ClaimChest", "ClaimPlaytime", "DeletePet", "LockPet", "PlaceBest", "PutInPen", "Train", "SetFtueStep",
	"ReturnToHub", "PromptPurchase", "PauseBoost", "RequestSnapshot", "SetSettings", "TeleportTo", "ChooseRescue", "WorkshopFx",
	"FrostGift", "FrostTrade", "FrostBuy", "FrostTrail", "FrostSeen", "Note", "UseCode", "Ask" }
for _, act in actions do
	for _, b in BAD do
		fire(hub, act, b)
	end
	task.wait()
end
-- Fly & Save Pets: ChooseRescue with payloads shaped like a real pick. No rescue is open in the hub and none of these
-- names a run of this player, so none may save a pet: a made-up or oversized run id, every slot, duplicates, slots out
-- of range, number slots (RemoteValidator lets only strings through), a Save All claim and pets named outright.
local RESCUE_BAD = { { RunId = "run", Slots = { "1" } }, { RunId = "run", Slots = { "1", "2", "3" } }, { RunId = "run", Slots = { "1", "1" } },
	{ RunId = "run", Slots = { "0", "4", "-1" } }, { RunId = "run", Slots = { "1", "2", "3", "1", "2", "3" } }, { RunId = "run", Slots = { 1, 2, 3 } },
	{ RunId = "run", Slots = "123" }, { RunId = "run", Slots = 7 }, { RunId = "run" }, { Slots = { "1" } }, { RunId = big, Slots = { "1" } },
	{ RunId = nan, Slots = { nan } }, { RunId = "run", Slots = { "1" }, SaveAll = true, MaxPicks = 3, Credit = true },
	{ RunId = "run", Slots = { "NebulaDragon" }, SpeciesId = "NebulaDragon", Rarity = "Secret" }, { RunId = "", Slots = {} } }
for _ = 1, 3 do
	for _, b in RESCUE_BAD do
		fire(hub, "ChooseRescue", b)
	end
	task.wait(0.3)
end
-- spam burst: 300 calls as fast as possible
for i = 1, 300 do
	fire(hub, actions[(i % #actions) + 1], nil)
end
task.wait(4)
local after = snap()
local gained = {}
for k, a in before do
	local b = after[k]
	-- his pen goes on earning meanwhile (PlaceBest is his own right): that is no gain
	local own = if k == "Stardust" then 2.2 * (p:GetAttribute("PenPerSec") or 0) * (os.clock() - t0 + 2) else 0
	if type(a) == "number" and type(b) == "number" and b > a + own then
		gained[k] = b - a
	end
end
return "FUZZ " .. HttpService:JSONEncode({ fired = fired, sendErrors = #errors, sendErrorSample = errors[1],
	before = before, after = after, gained = gained, inGame = p.Parent == Players, shadow = p:GetAttribute("ShadowScore") })
