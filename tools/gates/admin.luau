-- The admin panel (Systems/AdminServer) without Play: python tools/studio.py luau tools/gates/admin.luau
-- Its real Source with a stand-in game, save and hub: nobody but the maker gets anything, and each of his numbers lands in the save, kept in range.
local SSS, RS = game:GetService("ServerScriptService"), game:GetService("ReplicatedStorage")
local out, fails = {}, 0
local function check(name, ok, detail)
	table.insert(out, (if ok then "PASS " else "FAIL ") .. name .. (if detail then " | " .. tostring(detail) else ""))
	fails += if ok then 0 else 1
end
local okAll, err = pcall(function()
	local MAKER = 77
	local box = Instance.new("Folder") -- fresh copies: Studio keeps the first version it has required
	RS.Config:Clone().Parent, RS.Shared:Clone().Parent = box, box
	local stage = { CreatorId = MAKER, GetService = function(_, name) return if name == "ReplicatedStorage" then box else game:GetService(name) end }
	local chunk = assert(loadstring(SSS.Systems.AdminServer.Source, "=AdminServer"))
	setfenv(chunk, setmetatable({ game = stage }, { __index = getfenv() }))
	local Admin = chunk()
	local Shop, Luck = require(box.Config.ShopConfig), require(box.Shared.LuckMath)
	local function fresh()
		local t = SSS.Core.ProfileTemplate:Clone()
		local d = require(t)
		t:Destroy()
		return d
	end
	local data, calls, handler = nil, {}, nil
	local function note(name) return function(_, x) calls[name] = (calls[name] or 0) + 1 calls[name .. "With"] = x end end
	local hub = { RegisterAction = function(_, fn) handler = fn end, AttachWing = note("wing"), RefreshPedestals = note("pens"), SkipGiftTime = note("gifts"),
		AwardBreakthroughs = function(_, n) data.BestZone = math.max(data.BestZone, n) calls.award = n end,
		RaiseLevel = function(_, key) data.Levels[key] += 1 end }
	local pm = { GetData = function() return data end, SyncAttributes = note("sync"), RecomputeLuck = note("luck"), PushSnapshot = note("push"), StartOver = note("over") }
	local mods = { ProfileManager = pm, HubServer = hub, PetGachaServer = { GrantPet = function(_, id) calls.pet = id return if id == "StormDragon" then {} else nil end },
		EventServer = { StartMajor = function(id) calls.event = id end }, MonetizationServer = { LendPasses = note("passes") }, LeaderboardServer = { Forget = note("boards") } }
	Admin.Init({ Get = function(name) return mods[name] end })
	local function player(id, where)
		local a = { ActiveState = where or "Hub" }
		return { UserId = id, Parent = true, GetAttribute = function(_, k) return a[k] end, SetAttribute = function(_, k, v) a[k] = v end }
	end
	local function new()
		data, calls = fresh(), {}
		data.Levels = { V2 = 2, Income = 0, Luck = 0 }
	end
	new()
	local before, got = game:GetService("HttpService"):JSONEncode(data), {}
	for _, what in { "Stardust", "WingPower", "Snowflakes", "SaveAll", "Luck", "Wings", "Training", "Section", "Pen", "Tree", "Pet", "Boosts", "Rewards", "Event", "Passes", "StartOver" } do
		local ok, info = handler(player(5), { Do = what, Value = 9, Id = "StormDragon" })
		if ok or info.reason ~= "Not allowed" then table.insert(got, what) end
	end
	check("another player gets nothing, whatever he sends", #got == 0 and next(calls) == nil and game:GetService("HttpService"):JSONEncode(data) == before, table.concat(got, ","))
	local me = player(MAKER)
	local function go(what, v, more)
		local p = more or {}
		p.Do, p.Value = what, v
		return handler(me, p)
	end
	check("junk is refused", go("Nothing", 1) == false and handler(me, nil) == false and handler(me, { Do = 5 }) == false)
	check("not in the air", handler(player(MAKER, "Flying"), { Do = "Stardust", Value = 5 }) == false and data.Stardust == 0)
	check("money, Wing Power, Snowflakes", go("Stardust", 2.5e6) and data.Stardust == 2.5e6 and go("WingPower", 900) and data.WingPower == 900 and data.WingPowerLifetime >= 900 and go("Snowflakes", 400) and data.Snowflakes == 400)
	check("a number below zero or without end is kept in range", go("Stardust", -5) and data.Stardust == 0 and go("Stardust", 1e300) and data.Stardust == 1e15 and go("Stardust", 0 / 0) and data.Stardust == 0)
	data.PausedBoosts.SaveAllCredits = 2
	check("Save All 3, also when it was paused", go("SaveAll", 5) and data.SaveAllCredits == 5 and data.PausedBoosts.SaveAllCredits == nil)
	check("wings and training, at most 16", go("Wings", 99) and data.WingTier == 16 and data.EquippedWingTier == 16 and go("Training", 4) and data.Workshop.WingSize == 4 and data.Workshop.Glide == 4 and calls.wing == 2)
	data.ClaimedMilestones["7"] = true
	check("best section up and down", go("Section", 9) and data.BestZone == 9 and data.SeenZone == 9 and go("Section", 3) and data.BestZone == 3 and data.SeenZone == 3 and data.ClaimedMilestones["7"] == nil)
	check("pen and tree up and down, at most their last level", go("Pen", 50) and data.Levels.Income == #Shop.LadderByKey.Income.Costs and go("Pen", 2) and data.Levels.Income == 2 and go("Tree", 3) and data.Levels.Luck == 3)
	check("extra luck: so much on top of the sections' times number", go("Luck", 4) and Luck.MilestoneX(data.LuckAddBonus) == 5 and go("Luck", 200) and math.abs(Luck.MilestoneX(data.LuckAddBonus) - 201) < 1e-6 and go("Luck", 0) and Luck.MilestoneX(data.LuckAddBonus) == 1)
	check("a pet by its id, an unknown one is told", go("Pet", nil, { Id = "StormDragon" }) and go("Pet", nil, { Id = "Nobody" }) == false)
	check("boosts run, rewards are ready", go("Boosts") and data.TrainBoostExpiresUnix > os.time() + 800 and data.MoneyBoostExpiresUnix > os.time() + 800 and data.PotionLuckExpiresUnix > os.time() + 800 and go("Rewards") and next(data.IslandChestClaims) == nil and calls.gifts == 1)
	check("events by name only", go("Event", nil, { Id = "Storm" }) and calls.event == "Storm" and go("Event", nil, { Id = "Nope" }) == false)
	check("passes on and off", go("Passes", 1) and calls.passesWith == true and go("Passes", 0) and calls.passesWith == false)
	calls = {}
	check("start over, and nothing is pushed after it", go("StartOver") and calls.over == 1 and calls.push == nil)
	new()
	check("the boards of the week: an event changes no save, a number does, starting over counts again", go("Event", nil, { Id = "Storm" }) and data.Admin == false and calls.boards == nil
		and go("Stardust", 5) and data.Admin == true and calls.boards == 1 and go("StartOver") and data.Admin == false and calls.boards == 2)
end)
if not okAll then
	fails += 1
	table.insert(out, "FAIL exception " .. tostring(err))
end
return (if fails == 0 then "ADMIN PASS" else "ADMIN FAIL " .. fails) .. "\n" .. table.concat(out, "\n")
