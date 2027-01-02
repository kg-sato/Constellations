-- Codes, the first free playtime gift and Roblox's own two questions (Edit datamodel, no Play, no saves): python tools/studio.py luau tools/gates/codes.luau
-- Owner, 2027-01-02: "a small code box in settings, have the codes in the description". ProfileManager and HubServer run from their Source with a
-- stand-in clock, player and remotes, as in pause_boost: each code once a save, also after a rejoin, few tries, the off-switch; one gift without
-- the like and the group; the favorite and the notifications once in his life each, never early, never in one minute.
local SSS, RS = game:GetService("ServerScriptService"), game:GetService("ReplicatedStorage")
local tmp = Instance.new("Folder")
tmp.Name = "CodesTestTmp"
RS.Config:Clone().Parent, RS.Shared:Clone().Parent, SSS.Core.ProfileTemplate:Clone().Parent = tmp, tmp, tmp
tmp.Parent = game:GetService("ServerStorage")
local out, fails = {}, 0
local function check(name, ok, detail)
	table.insert(out, (if ok then "PASS " else "FAIL ") .. name .. (if detail ~= nil then " | " .. tostring(detail) else ""))
	fails += if ok then 0 else 1
end
local okAll, err = pcall(function()
	local T, Events = require(tmp.ProfileTemplate), require(tmp.Config.EventsConfig)
	local clone = SSS.Core.CodesConfig:Clone() -- a fresh copy: Studio keeps the first version it has required
	clone.Parent = tmp
	local Codes = require(clone)
	local now, live = 1767283200.0, true
	Events.FrostState = function()
		return { Live = live, Cycle = 1, Active = false }
	end
	local signal = { Connect = function() end }
	local players = { PlayerAdded = signal, PlayerRemoving = signal, GetPlayers = function()
		return {}
	end }
	local stage = {}
	function stage:GetService(name)
		return if name == "ReplicatedStorage" then tmp elseif name == "Players" then players else game:GetService(name)
	end
	local env = {
		game = stage, script = { Parent = tmp },
		workspace = { GetServerTimeNow = function()
			return now
		end, GetAttribute = function() end },
		os = { clock = function()
			return now
		end, time = function()
			return math.floor(now)
		end },
		task = setmetatable({ delay = function() end, spawn = function() end }, { __index = task }),
	}
	local function load(ms, tail)
		local src, n = string.gsub(ms.Source, "\nreturn " .. ms.Name .. "%s*$", "\nreturn " .. tail .. "\n")
		assert(n == 1, ms.Name .. ": last line not found")
		src = string.gsub(src, 'local CodesConfig = [^\n]+', "local CodesConfig = ...")
		local chunk = assert(loadstring(src, "=" .. ms.Name))
		setfenv(chunk, setmetatable(table.clone(env), { __index = getfenv() }))
		return chunk(Codes)
	end
	local remote = { FireClient = function() end, FireAllClients = function() end }
	local PM, reconcile, sanitize, profiles, usePm = load(SSS.Core.ProfileManager, "ProfileManager, reconcile, sanitize, profiles, function(c, r) ctx, snapshotRemote = c, r end")
	local Hub, acts, state, useHub = load(SSS.Systems.HubServer, "HubServer, actions, state, function(c, m) ctx, pm = c, m end")
	local said, off = {}, {}
	local mods = { ProfileManager = PM, HubServer = Hub, MonetizationServer = { OwnsPass = function()
		return false
	end, HasPass = function()
		return false
	end }, AnalyticsManager = { LogCustom = function(_, name, _, what)
		table.insert(said, name .. " " .. what)
	end, LogSource = function() end }, EventServer = { ActiveMajor = function() end }, PetGachaServer = { GrantPet = function() end }, OffSwitch = { WORDS = "resting", Is = function(name)
		return off[string.lower(name)] == true
	end } }
	local ctx = { Modules = mods, Get = function(name)
		return mods[name]
	end, Remotes = { Get = function()
		return remote
	end } }
	usePm(ctx, remote)
	useHub(ctx, PM)

	local player, data, attrs
	local function join(save) -- through JSON, as the store keeps it; a player of his own, as after a rejoin
		local http = game:GetService("HttpService")
		save = http:JSONDecode(http:JSONEncode(save))
		reconcile(save, T)
		sanitize(save)
		data, attrs = save, { ActiveState = "Hub" }
		player = { UserId = 1, Name = "Fake", DisplayName = "Fake", Parent = players, GetAttribute = function(_, k)
			return attrs[k]
		end, SetAttribute = function(_, k, v)
			attrs[k] = v
		end }
		profiles[player] = { Data = data }
		state[player] = { giftStart = now, gifts = {}, conns = {} }
	end
	local function use(code)
		local ok, info = acts.UseCode(player, { Code = code })
		return if ok then "Done" else info.reason, info
	end

	-- the table: nothing by chance, nothing unknown, nothing generous
	local kinds, fine, names = { Potion = 60, Train = 60, Money = 60 }, true, {}
	for _, def in Codes do
		fine = fine and not names[def.Code] and string.match(def.Code, "^[A-Z0-9]+$") ~= nil and #def.Code <= 24 and #def.Gifts > 0
		names[def.Code] = true
		for _, g in def.Gifts do
			fine = fine and (if g.Kind == "Snow" then g.Count > 0 and g.Count <= 150 else kinds[g.Kind] ~= nil and g.Minutes > 0 and g.Minutes <= kinds[g.Kind])
		end
	end
	check("the table: known kinds, small gifts, each code once, in capitals", fine and names.RELEASE and names.FROSTFALL)

	join({})
	local a, info = use("release")
	check("RELEASE in small letters: 2x Luck and 2x Training, 10 minutes each", a == "Done" and #info.Opened == 2 and data.PotionLuckExpiresUnix == math.floor(now) + 600 and data.TrainBoostExpiresUnix == math.floor(now) + 600, a)
	check("a second time: Already used, nothing more", use("RELEASE") == "Already used" and data.TrainBoostExpiresUnix == math.floor(now) + 600)
	check("FROSTFALL: Snowflakes", use("FrostFall") == "Done" and data.Snowflakes == 50, data.Snowflakes)
	check("the statistics name the code", table.concat(said, ",") == "CodeUsed RELEASE,CodeUsed FROSTFALL", table.concat(said, ","))
	join(data)
	check("after a rejoin: still used", use("RELEASE") == "Already used" and use("FROSTFALL") == "Already used" and data.Snowflakes == 50)

	join({})
	live = false
	check("FROSTFALL after the season: over, and not used up", use("FROSTFALL") == "This code is over" and data.Codes.FROSTFALL == nil and data.Snowflakes == 0)
	live = true
	off.coderelease = true
	check("the off-switch rests one code", use("RELEASE") == "resting" and use("FROSTFALL") == "Done" and data.Codes.RELEASE == nil)
	off = {}
	for _, bad in { "NOPE", "", 5, {}, 0 / 0 } do
		check("not a code: " .. tostring(bad), use(bad) == "Not a code")
	end
	check("five wrong ones: no more, not even a right one", use("RELEASE") == "Too many tries. Wait a minute!" and data.Codes.RELEASE == nil)
	local none = select(2, acts.UseCode(player, nil))
	check("no payload at all: refused", none.reason ~= nil)
	now += 61
	check("a minute later it goes", use("RELEASE") == "Done")
	local last = Codes[1]
	last.Ends, data.Codes = math.floor(now), {}
	check("a code whose day is past", use(last.Code) == "This code is over")
	last.Ends = nil
	data.Codes = {}

	-- the playtime gifts
	join({})
	now += 4 * 60 -- the gifts of 1 and 3 minutes are ready
	local ok, got = acts.ClaimPlaytime(player, {})
	check("the first gift of his life needs neither like nor group, and it is one", ok and #got.Opened == 1 and got.Opened[1].Index == 1 and attrs.FirstGiftOut == true, got.reason)
	ok, got = acts.ClaimPlaytime(player, { Index = 2 })
	check("the second one does", not ok and string.find(got.reason, "Like") ~= nil, got.reason)
	join(data)
	now += 10 * 60
	check("also after a rejoin", not (acts.ClaimPlaytime(player, {})))
	data.LikedGame = true
	check("the like alone is not enough", not (acts.ClaimPlaytime(player, {})))
	attrs.InGroup = true
	ok, got = acts.ClaimPlaytime(player, {})
	check("with both, all that are ready open", ok and #got.Opened >= 2, if ok then #got.Opened else got.reason)

	-- the favorite and the notifications
	local function ask(can)
		local good, i = acts.Ask(player, { Notify = can })
		return if good then i and i.What or "-" else "refused"
	end
	join({ PlaytimeSeconds = 599 })
	check("nothing is asked in his first ten minutes", ask(true) == "-" and next(data.Asked) == nil)
	data.PlaytimeSeconds = 600
	attrs.ActiveState = "Flying"
	check("nor away from the hub", ask(true) == "-")
	attrs.ActiveState = "Hub"
	check("the favorite first", ask(true) == "Favorite" and data.Asked.Favorite ~= nil)
	now += 59
	check("not both in a minute", ask(true) == "-")
	now += 2
	check("where Roblox would not show it, it is not used up", ask(false) == "-" and data.Asked.Notify == nil)
	check("then the notifications", ask(true) == "Notify")
	join(data)
	now += 1e6
	check("once in his life each", ask(true) == "-")
end)
tmp:Destroy()
if not okAll then
	check("ran to its end", false, err)
end
return table.concat(out, "\n") .. "\n" .. (if fails == 0 then "CODES PASS " else "CODES FAIL ") .. #out - fails .. "/" .. #out
