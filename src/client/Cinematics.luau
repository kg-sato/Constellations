--!nocheck
-- Cinematics (Day 12, docs/DAY12_PLAN.md B.2): short scenes for rewards in the hub, so the landing reveal stays the only
-- job of CutsceneClient. Two weights: a Scene (camera, letterbox, the avatar held, 3 to 5 s: Unbox, Wings, Merge, Index)
-- and a Pop (a 2D overlay over any window, about 2.7 s: what holds no pet).
--   Offer(action, info, toast)   HUDController.onHubResult hands every successful HubAction here; true = a scene took it
--                                and the toast is held for it (a dropped scene shows the toast after all)
--   Request(kind, data, opts)    queue a scene (opts.Toast shows if it is dropped, opts.Ttl seconds in the queue, opts.First = today's
--                                present: nothing else plays while State.DailyDue, HUDController's order of a join)
--   IsPlaying / Skip / Abort / Finished (Signal kind, how: "end" | "skip" | "abort" | "drop") / Register(kind, def)
-- Rules: a scene starts only in the hub on the ground (FlightState "Hub"), one at a time, at most 3 wait, 20 s each.
-- A tap skips from def.SkipAfter: Settle() shows the end state at once (a skip never hides what the player got).
-- Brief form (no camera, no bars, the avatar free): AutoTest, the same kind under 25 s ago, or no clear spot
-- round the avatar. A flight, a landing reveal or a death aborts. A watchdog ends a run
-- at Seconds + 3 whatever happens. Live attribute CineState = the kind while one plays ("" otherwise).
-- Pets that come with a reward: a gift shows them inside its own film (Unbox: a playtime gift, a chest, a day), a bundle in its own (Bundle). Day 7 (Grand) and what
-- comes without a box (Reveal: the event shop, called back) have Reveals: they end in the pets' reveal, the same as after a
-- rescue (Pets/RevealFilm, of several the rarest one's, then Pets/AllOfThem). It starts from inside the cloud the scene's film ended
-- in, or one that closes over the hub, and the window he came from is open again after it. All three are never dropped (Waits): they
-- wait until he stands in the hub with no window open, and the toast tells him meanwhile. Only AutoSkip ("Skip Pet Reveals") and
-- AutoTest leave the reveal out; the brief form shows the pets then.
-- Every one that brings a pet ends with two buttons, PUT IN PEN and CONTINUE (UI/PenOffer; st.Ask: Cine/Sets holds the film's last picture for it, a brief
-- form calls it itself, Pets/RevealFilm has its own).
-- Films (2026-12-21, docs/FILM_PLAN.md): a def with Film = a film module (Cine/Sets*) plays on its own set far from the hub
-- with a copy of the character (Cine/Sets.Run), whole or as its short cut: def.Short(data, seconds since the last one), or
-- data.Short from the QA seam. def.Bosses: a boss in it has an entrance of its own (Cine/BossFilm).
-- Studio QA seam on the LocalPlayer: QACine = JSON {"Kind": "Wings", "Data": {...}}, or what the server would send:
-- {"Result": a HubAction's name, "Info": its answer}, {"Toast": the "Reward" notice of a purchase} (or "skip" / "abort"),
-- QA_CineHold = seconds to hold the end state, QACineMarks = the beat marks of the last run, QACineFresh = true turns off
-- the quick-repeat brief form, QAReduced = true plays the next scene with Reduce Shakes. A film writes its length, shots and
-- frame time to QAFilm (tools/cine_clip.py).
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")
local GuiService = game:GetService("GuiService")
local ProximityPromptService = game:GetService("ProximityPromptService")
local MarketplaceService = game:GetService("MarketplaceService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local Signal = require(Shared:WaitForChild("Signal"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local FXKit = require(script.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local BodyPose = require(script.Parent:WaitForChild("Flight"):WaitForChild("BodyPose"))

local Cinematics = {}
Cinematics.Finished = Signal.new()

local IS_STUDIO = RunService:IsStudio()
local QUEUE_MAX, TTL, REPEAT_BRIEF = 3, 20, 25

local ctx, State = nil, nil
local Cam, PVC, RS, UI, CineUI, SM = nil, nil, nil, nil, nil, nil
local Impact, Sets, BossFilm = nil, nil, nil
local RevealFilm, CloudCover, PenOffer = nil, nil, nil
local defs = {}
local queue = {}
local run = nil -- the scene playing now
local lastEnd = {} -- kind -> os.clock() it ended
local token = 0
local pumping = false
local buying = nil -- since when Roblox's purchase window is open
local burstHolder: Folder? = nil
local bursts = {} -- name -> FXKit burst, built once

function Cinematics.Register(kind, def)
	defs[kind] = def
end

function Cinematics.IsPlaying()
	return run ~= nil
end

local function lp()
	return Players.LocalPlayer
end

local function humanoid()
	local c = lp().Character
	return c and c:FindFirstChildOfClass("Humanoid"), c
end

local function loadIn(folder, name)
	local f = script.Parent:FindFirstChild(folder)
	local ms = f and f:FindFirstChild(name)
	if not ms then
		return nil
	end
	local ok, mod = pcall(require, ms)
	if not ok then
		warn("[Cinematics] " .. name .. " failed to load: " .. tostring(mod))
		return nil
	end
	return mod
end

local function sfx(key, opts)
	if State then
		State.PlaySfx(key, opts)
	end
end

------------------------------------------------------------------------------------------------------------ queue

local function showToast(item)
	if item.toast and State then
		State.Toast("Reward", { Text = item.toast })
	end
end

-- a waiting scene can start: hub, on the ground, alive, no landing reveal; a Scene that waited never closes a window
local function gateOpen(item)
	if not State or State.FlightState ~= "Hub" or (lp():GetAttribute("ActiveState") or "Hub") ~= "Hub" or lp():GetAttribute("Training") == true then
		return false
	end
	if State.DailyDue and not item.first then
		return false
	end
	if State.CineBusy ~= nil then -- a film of another module (Cine/FlightFilm) has the avatar, the camera and the HUD
		return false
	end
	local loading = lp().PlayerGui:FindFirstChild("LoadingScreen")
	if loading and loading:FindFirstChild("Root") then -- a bundle paid for just before he left is given as he comes back
		return false
	end
	if buying and defs[item.kind].Waits and os.clock() - buying < 120 then
		return false
	end
	local hum = humanoid()
	if not hum or hum.Health <= 0 or hum.FloorMaterial == Enum.Material.Air then
		return false
	end
	local def = defs[item.kind]
	if def.Weight == "Scene" and SM and SM.IsOpen() and os.clock() - item.born > 0.6 then
		return false -- it waited: let the player finish with the window
	end
	return UserInputService:GetFocusedTextBox() == nil
end

local playOne -- forward

local function pump()
	if pumping then
		return
	end
	pumping = true
	task.spawn(function()
		while #queue > 0 do
			for i, item in if run then {} else queue do -- one that has to wait holds nobody up
				local age = os.clock() - item.born
				if defs[item.kind].Waits and age > 1 then
					showToast(item)
					item.toast = nil
				end
				if age > item.ttl then
					table.remove(queue, i)
					showToast(item)
					Cinematics.Finished:Fire(item.kind, "drop")
					break
				elseif gateOpen(item) then
					table.remove(queue, i)
					local ok, err = pcall(playOne, item)
					if not ok then
						warn("[Cinematics] " .. item.kind .. " failed: " .. tostring(err))
						if run then -- it broke between its start and its end: he gets his game back
							run, State.CineBusy, State.BodyPosed = nil, nil, nil
							lp():SetAttribute("CineState", "")
							RunService:UnbindFromRenderStep("ConstellationCine")
							local hum = humanoid()
							if hum and hum.WalkSpeed == 0 then
								local born = game:GetService("StarterPlayer")
								hum.WalkSpeed, hum.JumpPower, hum.JumpHeight = born.CharacterWalkSpeed, born.CharacterJumpPower, born.CharacterJumpHeight
							end
							if Cam and State.FlightState == "Hub" then
								Cam.SetMode("Default")
							end
							local cc = ctx and ctx.Get("CutsceneClient")
							if cc and type(cc.SetHud) == "function" then
								cc.SetHud(true)
							end
						end
					end
					break
				end
			end
			task.wait(0.15)
		end
		pumping = false
	end)
end

function Cinematics.Request(kind, data, opts)
	local def = defs[kind]
	if not def or not State then
		return false
	end
	opts = opts or {}
	if kind == "Merge" then -- a newer merge replaces a waiting one
		for i = #queue, 1, -1 do
			if queue[i].kind == "Merge" then
				table.remove(queue, i)
			end
		end
	end
	if #queue >= QUEUE_MAX and not def.Waits then
		local dropped = false
		for i, it in queue do
			if defs[it.kind].Weight == "Pop" then
				table.remove(queue, i)
				showToast(it)
				dropped = true
				break
			end
		end
		if not dropped then
			return false
		end
	end
	if def.Film and def.Bosses and BossFilm then -- the entrance of the boss that is in it loads while he waits for the film
		task.spawn(BossFilm.LoadFor, def.Film, data and data.Pets)
	end
	table.insert(queue, { kind = kind, data = data or {}, toast = opts.Toast, first = opts.First, born = os.clock(), ttl = if def.Waits then math.huge else opts.Ttl or TTL })
	pump()
	return true
end

------------------------------------------------------------------------------------------------------------ offer

local KIND_LOOK = { -- Pop tile colour and icon by gift kind (PlaytimeScreen's colours)
	Stardust = { Color3.fromHex("#6BEA6B"), "icon_cash" }, -- Day 20: money green
	Potion = { Color3.fromHex("#7DF27A"), "icon_potion" },
	Money = { Color3.fromHex("#FF8C2E"), "icon_cash_sack" }, -- the boosts (PlaytimeScreen's colours)
	Train = { Color3.fromHex("#4FA8FF"), "icon_wingpower" },
	Luck = { Color3.fromHex("#7DF27A"), "icon_luck" },
	SaveAll = { Color3.fromHex("#FF6FA8"), "icon_save3" },
}

local function tile(kind, text, count)
	local look = KIND_LOOK[kind] or KIND_LOOK.Stardust
	return { Color = look[1], Icon = look[2], Text = text, Count = count }
end

-- money = what the claim pays beside its gifts (a day of the calendar)
local function giftTiles(opened, money)
	local tiles, pets, dust, kinds, minutes, saves = {}, {}, tonumber(money) or 0, {}, {}, 0
	for _, g in opened do
		if g.Kind == "Stardust" then
			dust += tonumber(g.Stardust) or 0
		elseif g.Kind == "Potion" or g.Kind == "Money" or g.Kind == "Train" then
			if not minutes[g.Kind] then
				table.insert(kinds, g.Kind)
			end
			minutes[g.Kind] = (minutes[g.Kind] or 0) + (tonumber(g.Minutes) or 0) -- two of a kind run one after the other
		elseif g.Kind == "Pet" and type(g.Pet) == "table" then
			table.insert(pets, g.Pet)
		elseif g.Kind == "SaveAll" then
			saves += tonumber(g.Count) or 0
		end
	end
	if dust > 0 then
		table.insert(tiles, tile("Stardust", "+$" .. UITheme.fmtShort(dust), dust))
	end
	if saves > 0 then
		table.insert(tiles, tile("SaveAll", "SAVE ALL 3\nNEXT LANDING"))
	end
	for _, kind in kinds do
		local word = if kind == "Money" then "MONEY" elseif kind == "Train" then "TRAINING" else "LUCK"
		table.insert(tiles, tile(kind, string.format("x2 %s\n%d MIN", word, minutes[kind])))
	end
	return tiles, pets
end

-- what hatched out of Winter Eggs, bought with Robux or with Snowflakes: ids = the species in their order
function Cinematics.Hatch(ids, toastText)
	local pets = {}
	for i, id in ids do
		pets[i] = { SpeciesId = id, Rarity = PetsConfig.ById[id].Rarity, SizeTier = "Normal", MutMod = "None" }
	end
	return Cinematics.Request("Eggs", { Title = "WINTER EGG!", Pets = pets }, { Toast = toastText })
end

function Cinematics.Offer(action, info, toastText)
	if not State or type(info) ~= "table" then
		return false
	end
	if action == "PromptPurchase" then
		buying = os.clock()
		return false
	end
	local pet = type(info.Opened) == "table" and #select(2, giftTiles(info.Opened)) > 0
	if State.FlightState ~= "Hub" and not pet then -- a pet waits for him
		return false
	end
	if action == "BuyWing" and tonumber(info.Tier) then
		return Cinematics.Request("Wings", { Tier = tonumber(info.Tier), Name = info.Name, Worn = tonumber(info.Worn) }, { Toast = toastText })
	elseif action == "FrostBuy" and info.Id == "Olympus" then -- Frostfall's Olympus Potion: a film where the player stands (Cine/PotionFilm)
		local auto = lp():GetAttribute("AutoTest")
		local film = not run and not (type(auto) == "string" and auto ~= "") and loadIn("Cine", "FlightFilm")
		return film and film.Run("PotionFilm", { Done = function()
			showToast({ toast = toastText })
		end }) ~= nil
	elseif action == "MergePets" and type(info.SpeciesId) == "string" then
		local owned = State.Profile.OwnedPets
		local pet = type(owned) == "table" and info.Uid and owned[info.Uid]
		local mut = if type(pet) == "table" and type(pet.MutMod) == "string" then pet.MutMod else "None"
		return Cinematics.Request("Merge", { Uid = info.Uid, SpeciesId = info.SpeciesId, SizeTier = info.SizeTier, From = info.From, MutMod = mut }, { Toast = toastText })
	elseif action == "ClaimIndexReward" and tonumber(info.ZoneId) then
		return Cinematics.Request("Index", { ZoneId = tonumber(info.ZoneId), Reward = info.Reward, Stardust = tonumber(info.Stardust) or 0 }, { Toast = toastText })
	end
	if type(info.Opened) ~= "table" then
		return false
	end
	local tiles, pets = giftTiles(info.Opened, info.Stardust)
	local kind, skin, title, icon = "Unbox", "Grand", nil, nil
	if action == "ClaimPlaytime" then
		local first = info.Opened[1]
		local def = first and EventsConfig.Playtime[tonumber(first.Index) or 0]
		skin, icon = "Gift", "icon_gift"
		title = if #info.Opened > 1 then string.format("x%d GIFTS", #info.Opened) elseif def then def.At .. " MIN GIFT" else "GIFT"
	elseif action == "ClaimDaily" then
		if tonumber(info.LuckX) then
			table.insert(tiles, tile("Luck", "x" .. info.LuckX .. " LUCK"))
		end
		title, icon = "DAY " .. tostring(info.Day or "?"), "icon_daily"
		kind = if info.Day == #EventsConfig.Daily.Rewards then "Grand" else "Unbox"
	elseif action == "ClaimChest" then
		local names = { ["1h"] = "HOURLY CHEST", ["6h"] = "6 HOUR CHEST", ["24h"] = "DAILY CHEST" }
		title, icon = names[tostring(info.Chest)] or "CHEST", "icon_chest"
		skin = if info.Chest == "24h" then "Grand" else "Gift"
	end
	if not title then
		return false
	end
	local opts = { Toast = toastText, First = action == "ClaimDaily" }
	if #pets > 0 then
		return Cinematics.Request(kind, { Skin = skin, Title = title, Pets = pets, Tiles = tiles }, opts)
	end
	return Cinematics.Request("Pop", { Title = title, Icon = icon, Tiles = tiles }, opts)
end

------------------------------------------------------------------------------------------------------------ stage

local RAY = RaycastParams.new()
RAY.FilterType = Enum.RaycastFilterType.Exclude

local function rayIgnore()
	local list = {}
	for _, p in Players:GetPlayers() do
		if p.Character then
			table.insert(list, p.Character)
		end
	end
	for _, n in { "PetVisuals", "FXKitPool", "AerialFX", "CineFX" } do
		local f = workspace:FindFirstChild(n)
		if f then
			table.insert(list, f)
		end
	end
	RAY.FilterDescendantsInstances = list
end

-- the stage frame: feet at the origin, +Z toward the camera, +X the camera's right. nil when no side is clear.
local function findSpot(def, data)
	local _, char = humanoid()
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local cam = workspace.CurrentCamera
	if not root or not cam then
		return nil
	end
	rayIgnore()
	local hum = char:FindFirstChildOfClass("Humanoid")
	local standY = (if hum and hum.RigType == Enum.HumanoidRigType.R15 then hum.HipHeight else 2) + root.Size.Y / 2
	local feet = root.Position - Vector3.new(0, standY, 0)
	local d = cam.CFrame.Position - root.Position
	local base = math.atan2(d.X, d.Z)
	local reach = (def.Reach and def.Reach(data)) or 16
	local spots = (def.Spots and def.Spots(data)) or { Vector3.new(3, 0, 1.5) }
	for _, off in { 0, 25, -25, 60, -60, 180 } do
		local yaw = base + math.rad(off)
		local toCam = Vector3.new(math.sin(yaw), 0, math.cos(yaw))
		local origin = CFrame.lookAt(feet, feet - toCam)
		local head = feet + Vector3.new(0, 4, 0)
		local camAt = feet + toCam * reach + Vector3.new(0, 4, 0)
		if not workspace:Raycast(head, camAt - head, RAY) then
			local floorOk = true
			for _, s in spots do
				local p = origin * s
				local hit = workspace:Raycast(p + Vector3.new(0, 4, 0), Vector3.new(0, -9, 0), RAY)
				local blocked = workspace:Raycast(head, (p + Vector3.new(0, 1.5, 0)) - head, RAY) ~= nil
				if not hit or blocked then
					floorOk = false
					break
				end
			end
			if floorOk then
				return origin, yaw
			end
		end
	end
	return nil
end

local function burstOf(name, layersFn)
	local b = bursts[name]
	if b then
		return b
	end
	if not burstHolder or not burstHolder.Parent then
		local f = Instance.new("Folder")
		f.Name = "CineFX"
		f.Parent = workspace
		burstHolder = f
	end
	local layers = layersFn()
	if #layers == 0 then
		return nil
	end
	b = FXKit.burst(burstHolder, "Cine" .. name, layers)
	bursts[name] = b
	return b
end

-- the HUD, touch controls and letterbox (CutsceneClient owns the letterbox helper)
local function setHud(on)
	local cc = ctx and ctx.Get("CutsceneClient")
	if cc and type(cc.SetHud) == "function" then
		cc.SetHud(on)
	end
end

local function holdAvatar(on, saved)
	local hum = humanoid()
	if not hum then
		return saved
	end
	if on then
		local born = game:GetService("StarterPlayer") -- held already (0): give back the speed characters are born with
		saved = {
			walk = if hum.WalkSpeed > 0 then hum.WalkSpeed else born.CharacterWalkSpeed,
			jump = if hum.UseJumpPower
				then (if hum.JumpPower > 0 then hum.JumpPower else born.CharacterJumpPower)
				else (if hum.JumpHeight > 0 then hum.JumpHeight else born.CharacterJumpHeight),
		}
		hum.WalkSpeed = 0
		hum.JumpPower, hum.JumpHeight = 0, 0
	elseif saved then
		hum.WalkSpeed = saved.walk
		if hum.UseJumpPower then
			hum.JumpPower = saved.jump
		else
			hum.JumpHeight = saved.jump
		end
	end
	return saved
end

------------------------------------------------------------------------------------------------------------ one run

local function testing()
	local at = lp():GetAttribute("AutoTest")
	return type(at) == "string" and at ~= ""
end

local function brief(item, def)
	local s = State.Settings
	if (def.Reveals and not def.Film) or testing() or (def.Film and not (Sets and Sets.Ready())) then
		return true
	end
	local fresh = IS_STUDIO and lp():GetAttribute("QACineFresh") == true -- cine_clip films the same kind back to back
	if not fresh and not def.Whole and os.clock() - (lastEnd[item.kind] or -100) < REPEAT_BRIEF then
		return true
	end
	return def.Pet == true and s.AutoSkip == true
end

local function reveals(item, def)
	return def.Reveals == true and RevealFilm ~= nil and #(item.data.Pets or {}) > 0 and State.Settings.AutoSkip ~= true and not testing()
end

local function makeStage(item, def, full)
	token += 1
	local st = { data = item.data, kind = item.kind, full = full, tok = token, t0 = os.clock(), owned = {}, marks = {} }
	st.pvc, st.rs, st.ui, st.cine, st.cam = PVC, RS, UI, CineUI, Cam
	st.wrap = if ctx and ctx.PerfStats then ctx.PerfStats.Wrap else function(_, fn)
		return fn
	end
	function st.alive()
		return st.tok == token and not st.stop
	end
	function st.t()
		return os.clock() - st.t0
	end
	-- false = stop now (a skip or an abort)
	function st.wait(s)
		local t1 = os.clock() + s
		while os.clock() < t1 do
			if not st.alive() then
				return false
			end
			task.wait()
		end
		return st.alive()
	end
	function st.mark(name)
		table.insert(st.marks, string.format("%s=%.2f", name, st.t()))
	end
	function st.own(x)
		table.insert(st.owned, x)
		return x
	end
	function st.at(x, y, z)
		return (st.origin * CFrame.new(x, y, z)).Position
	end
	-- o: Focus, Yaw (degrees from the stage's +Z), D, H, L, F, R, O, Snap
	function st.shot(o)
		if not st.full or not Cam then
			return
		end
		Cam.SetCutsceneShot({ Focus = o.Focus, Yaw = st.yaw0 + math.rad(o.Yaw or 0), Distance = o.D or 14, Height = o.H or 4, LookHeight = o.L or 2,
			Fov = o.F, Rate = o.R or 4, OrbitSpeed = o.O, Snap = o.Snap, KeepYaw = o.Keep })
	end
	function st.shake(m, d)
		State.Signals.CameraShake:Fire(m, d)
		if m >= 0.9 and Impact then -- Day 12: the big beats (the burst, the slam) also rush speed lines in
			Impact.Lines(math.min(1, m / 1.6))
		end
	end
	function st.punch(fov, d)
		State.Signals.FovPunch:Fire(fov, d)
	end
	function st.sfx(key, opts)
		sfx(key, opts)
	end
	-- a layered burst built once per name (layersFn returns FXKit layers) and played at cf
	function st.burst(name, layersFn, cf, color, scale)
		local b = burstOf(name, layersFn)
		if b then
			FXKit.play(b, cf, color, scale, nil, FXKit.Global)
		end
	end
	-- the avatar's body: a named BodyPose, blended in over `s` seconds
	function st.pose(name, s)
		if not st.rig then
			return
		end
		st.poseFrom = table.clone(st.poseCur)
		st.poseGoal = BodyPose.Get(name, st.rig)
		st.poseT0, st.poseDur = os.clock(), math.max(s or 0.25, 0.01)
	end
	-- the own wings (WingMotion mode), nil = back to normal
	function st.wings(mode)
		State.CineWings = mode
	end
	-- turn the avatar to face a world point over 0.2 s
	function st.face(p)
		local _, char = humanoid()
		local root = char and char:FindFirstChild("HumanoidRootPart")
		if root then
			local flat = Vector3.new(p.X, root.Position.Y, p.Z)
			if (flat - root.Position).Magnitude > 0.2 then
				root.CFrame = CFrame.lookAt(root.Position, flat)
			end
		end
	end
	return st
end

local function smooth(u)
	return u * u * (3 - 2 * u)
end

local STORM = Color3.fromRGB(120, 134, 178) -- the light on the clouds that open onto the reveal's storm

-- the reveal of the pets in st.data, behind the clouds from one place to the other and back
local function reveal(st)
	local cam, data = workspace.CurrentCamera, st.data
	local cam0, over = cam.CFrame, false
	UI.TapSkips(false)
	st.stop, st.showing = nil, true -- a tap has cut the box short; from here on the taps are the reveal's own
	if not CloudCover.Covered() then -- after the box he is in its film's cloud already
		CloudCover.Look()
		CloudCover.Wind(true)
		CloudCover.Close()
	end
	if st.stop ~= "abort" then
		st.shut()
		if not data.Only then -- (theirs is a sunny place)
			CloudCover.Look(STORM)
		end
		task.spawn(function()
			while not over do
				if st.stop == "abort" then
					RevealFilm.Close()
				end
				task.wait()
			end
		end)
		local ok, err = pcall(RevealFilm.Play, { All = data.Pets, Only = data.Only, First = data.First, Open = function()
			CloudCover.Open(0.5)
		end })
		over = true
		if not ok then
			warn("[Cinematics] the reveal failed: " .. tostring(err))
		end
		CloudCover.Look()
	end
	if st.stop ~= "abort" then
		CloudCover.Wind(true)
		CloudCover.Close()
	end
	RevealFilm.Close()
	if State.FlightState == "Hub" then
		cam.CFrame = cam0 -- the game's camera takes it from here in this same frame (playOne)
	end
	if CloudCover.Covered() then
		task.spawn(CloudCover.Open, 0.7)
	end
end

playOne = function(item)
	local def = defs[item.kind]
	local quick, shows = brief(item, def), reveals(item, def)
	local full = shows or not quick
	local st = makeStage(item, def, full)
	st.reveals = shows
	local pets = if item.kind == "Merge" then { item.data } elseif def.Pet then item.data.Pets or {} else {}
	if #pets > 0 and PenOffer and not shows then
		local low = if quick or item.kind == "CallBack" or item.kind == "Eggs" and #pets > 1 then 0.5
			elseif item.kind == "Merge" or item.kind == "Eggs" then nil -- the picture's right side is free: they stand there
			else 0.4 -- a box's other rewards stand at the right
		function st.Ask()
			UI.TapSkips(false)
			return PenOffer.Ask({ Pets = pets, Low = low, Keys = not quick, Alive = function()
				return run == st and st.stop ~= "abort"
			end })
		end
	end
	run = st
	State.CineBusy = item.kind
	lp():SetAttribute("CineState", item.kind)
	local how = "end"
	local reopen = item.reopen

	if def.Weight == "Pop" then
		-- a 2D overlay over whatever is open; CineUI.Pop yields until it is gone (a tap shortens it)
		local ok, err = pcall(CineUI.Pop, item.data, { Alive = st.alive })
		if not ok then
			warn("[Cinematics] Pop failed: " .. tostring(err))
		end
		lastEnd[item.kind] = os.clock()
		run = nil
		State.CineBusy = nil
		lp():SetAttribute("CineState", "")
		Cinematics.Finished:Fire(item.kind, if st.stop == "skip" then "skip" else "end")
		return
	end

	-- a film on its own set, a Scene with its stage round the avatar, or the brief form; then the pets' reveal
	local film = if quick then nil elseif def.FilmFor then def.FilmFor(item.data) else def.Film
	local away = film ~= nil or shows -- not in the hub
	if shows then -- its world loads meanwhile
		task.spawn(function()
			local rarest = RevealFilm.Rarest(item.data.Pets)
			RevealFilm.Prepare(rarest.SpeciesId, rarest.Rarity, rarest.Zone)
		end)
	end
	if full and not away then
		local origin, yaw = findSpot(def, item.data)
		if origin then
			st.origin, st.yaw0 = origin, yaw
		else
			full = false
			st.full = false
		end
	end
	if not st.origin then
		local _, char = humanoid()
		local root = char and char:FindFirstChild("HumanoidRootPart")
		local cam = workspace.CurrentCamera
		local p = if root then root.Position - Vector3.new(0, 3, 0) else Vector3.zero
		local d = if cam and root then cam.CFrame.Position - root.Position else Vector3.zAxis
		d = Vector3.new(d.X, 0, d.Z)
		d = if d.Magnitude > 0.01 then d.Unit else Vector3.zAxis
		st.origin, st.yaw0 = CFrame.lookAt(p, p - d), math.atan2(d.X, d.Z)
	end
	local saved, conns = nil, {}
	local _, char = humanoid()
	function st.shut() -- closes the window this was started from; a film does it once he stands there ready, or his old wings come a moment late
		if SM and SM.IsOpen() then
			reopen = SM.Current()
			SM.Close(true)
			if away then
				task.defer(setHud, false) -- the window had put the HUD away, so its end brings the HUD back, over the film
			end
		end
	end
	if full then
		if not away then
			st.shut()
		end
		-- a running hub tour (TutorialCine) ends on the Heartbeat after CineBusy is set and hands the HUD and the camera back:
		-- let it, or it takes them away from the scene
		for _ = 1, 2 do
			RunService.Heartbeat:Wait()
		end
		saved = holdAvatar(true)
		setHud(false)
		ProximityPromptService.Enabled = false
		if not away then
			st.face(st.origin.Position - st.origin.LookVector * 10)
		end
		if Cam and not away then
			Cam.SetMode("Cutscene")
			Cam.SetCutsceneShot({ Focus = st.at(0, 0, 0), Yaw = st.yaw0, Distance = 16, Height = 4, LookHeight = 2.4, Rate = 4 })
		end
		if RS and not away then
			pcall(RS.Open, "Pop", false)
			pcall(RS.Ground) -- the dimmer on-the-ground look: the circles burnt the grass white
		end
		if PVC then
			PVC.SpawnRevealPets({}, st.origin)
		end
		-- other players and their pets near the stage step aside (local only)
		for _, p in Players:GetPlayers() do
			if p ~= lp() and p.Character then
				local r = p.Character:FindFirstChild("HumanoidRootPart")
				if r and (r.Position - st.origin.Position).Magnitude < 18 then
					for _, d in p.Character:GetDescendants() do
						if d:IsA("BasePart") or d:IsA("Decal") then
							d.LocalTransparencyModifier = 1
							table.insert(st.owned, function()
								d.LocalTransparencyModifier = 0
							end)
						end
					end
				end
			end
		end
		-- the body pose: applied after the Animator, every simulation step
		if char and not away then
			st.rig = BodyPose.Bind(char)
		end
		if st.rig then
			st.poseCur = table.clone(BodyPose.Get("stand", st.rig))
			st.poseFrom, st.poseGoal = table.clone(st.poseCur), BodyPose.Get("stand", st.rig)
			st.poseT0, st.poseDur = os.clock(), 0.2
			State.BodyPosed = true
			table.insert(conns, RunService.PreSimulation:Connect(function()
				if not st.rig then
					return
				end
				local u = math.clamp((os.clock() - st.poseT0) / st.poseDur, 0, 1)
				BodyPose.Mix(st.poseFrom, st.poseGoal, smooth(u), st.poseCur)
				BodyPose.Apply(st.rig, st.poseCur, math.clamp(st.t() / 0.2, 0, 1))
				BodyPose.Ground(st.rig)
			end))
		end
		if not away then
			RunService:BindToRenderStep("ConstellationCine", Enum.RenderPriority.Camera.Value - 2, st.wrap("Cine", function(dt)
				if PVC then
					PVC.StepReveal(dt)
				end
				if RS then
					pcall(RS.Step, dt, st.origin.Position, 0)
				end
			end))
		end
	end

	-- skip: a tap from SkipAfter (UI's tap catcher), or Cinematics.Skip()
	local skipConn = nil
	if UI and UI.SkipPressed then
		skipConn = UI.SkipPressed:Connect(function()
			if run == st and st.t() >= (def.SkipAfter or 1) and not st.stop and not st.showing then
				st.stop = "skip"
			end
		end)
	end
	task.delay(def.SkipAfter or 1, function()
		if run == st and UI and (if shows then film and not st.showing else full) then
			UI.TapSkips(true)
		end
	end)
	-- watchdog; while a film waits for the player's press (film.Hold, UI/QteUI) it does not count
	local seconds = ((def.Seconds and def.Seconds(item.data, full)) or 5) + (if st.Ask then PetsConfig.Wake.Ask + 11 else 0) -- (the longest count, the two buttons)
	task.spawn(function()
		local left = seconds + 3
		while run == st and left > 0 do
			local dt = task.wait(0.2)
			if not (st.film and st.film.Hold) then
				left -= dt
			end
		end
		if run == st and not st.stop then
			warn("[Cinematics] watchdog ended " .. item.kind)
			st.stop = "abort"
		end
	end)
	-- abort on a flight, a landing reveal or a death
	table.insert(conns, State.Signals.FlightStateChanged:Connect(function(s)
		if s ~= "Hub" and run == st then
			st.stop = "abort"
			holdAvatar(false, saved) -- now, so the flight does not save the 0 of this scene's hold as its own
			saved = nil
		end
	end))
	table.insert(conns, State.Signals.RevealStarted:Connect(function()
		if run == st then
			st.stop = "abort"
		end
	end))
	local hum = humanoid()
	if hum then
		table.insert(conns, hum.Died:Connect(function()
			if run == st then
				st.stop = "abort"
			end
		end))
	end

	st.mark("start")
	local okRun, err = pcall(function()
		if def.Open then
			def.Open(st)
		end
		if film then
			local short = item.data.Short
			if short == nil then
				short = def.Short ~= nil and def.Short(item.data, os.clock() - (lastEnd[item.kind] or -1e6))
			end
			how = (if def.Bosses and BossFilm then BossFilm else Sets).Run(st, film, short)
		elseif not quick and full then
			def.Beats(st)
		elseif def.Brief then
			def.Brief(st)
		else
			if def.Settle then
				def.Settle(st)
			end
			st.wait(2)
		end
		if shows and how ~= "abort" and st.stop ~= "abort" then
			reveal(st)
		end
	end)
	if not okRun then
		warn("[Cinematics] " .. item.kind .. " beats failed: " .. tostring(err))
	end
	-- a skip shows the end state for a moment (a second tap ends it); an abort ends at once. A film did both on its set
	if away then
		how = if okRun and st.stop ~= "abort" then how else "abort"
	elseif st.stop == "skip" and def.Settle then
		how = "skip"
		local tok = token
		st.stop = nil -- Settle may wait
		pcall(def.Settle, st)
		local tap = false
		local c2 = if UI and UI.SkipPressed then UI.SkipPressed:Connect(function()
			tap = true
		end) else nil
		local t1 = os.clock() + (def.Hold or 0.9)
		while os.clock() < t1 and not tap and token == tok and st.stop ~= "abort" do
			task.wait()
		end
		if c2 then
			c2:Disconnect()
		end
	elseif st.stop == "abort" then
		how = "abort"
	end
	local hold = IS_STUDIO and tonumber(lp():GetAttribute("QA_CineHold"))
	if hold and hold > 0 and how ~= "abort" and not shows then
		task.wait(hold)
	end
	st.mark("end")
	if IS_STUDIO then
		lp():SetAttribute("QACineMarks", table.concat(st.marks, " "))
	end

	-- the end, whatever happened
	token += 1
	if skipConn then
		skipConn:Disconnect()
	end
	for _, c in conns do
		c:Disconnect()
	end
	for i = #st.owned, 1, -1 do
		local x = st.owned[i]
		pcall(function()
			if typeof(x) == "Instance" then
				x:Destroy()
			elseif typeof(x) == "RBXScriptConnection" then
				x:Disconnect()
			elseif type(x) == "function" then
				x()
			end
		end)
	end
	if CineUI then
		pcall(CineUI.HideTitle)
	end
	if full then
		RunService:UnbindFromRenderStep("ConstellationCine")
		if UI then
			pcall(UI.Hide)
		end
		if RS and not away then
			pcall(RS.End)
		end
		if shows then
			RevealFilm.Close() -- cut off before it began: what it had ready goes too
		end
		if PVC then
			PVC.SpawnRevealPets({}, st.origin)
		end
		if st.rig then
			BodyPose.Release(st.rig)
			st.rig = nil
		end
		State.BodyPosed = nil
		if Cam and State.FlightState == "Hub" then -- a flight that cut the scene short already has the camera
			Cam.SetMode("Default")
		end
		setHud(true)
		ProximityPromptService.Enabled = true
		holdAvatar(false, saved)
	end
	State.CineWings = nil
	lastEnd[item.kind] = os.clock()
	run = nil
	State.CineBusy = nil
	lp():SetAttribute("CineState", "")
	if reopen and def.Reopen and how ~= "abort" and SM then
		local after = nil -- more pets wait: they come at once, and he is back at the window after them
		for _, it in queue do
			after = after or defs[it.kind].Waits and it
		end
		if after then
			after.reopen = after.reopen or reopen
		else
			local args = if type(def.Reopen) == "function" then def.Reopen(item.data) else nil
			task.defer(SM.Open, reopen, args)
		end
	end
	Cinematics.Finished:Fire(item.kind, how)
end

function Cinematics.Skip()
	if run and run.showing then
		UI.SkipPressed:Fire()
	elseif run then
		run.stop = "skip"
	end
end

function Cinematics.Abort()
	if run then
		run.stop = "abort"
	end
	for _, it in queue do
		showToast(it)
	end
	table.clear(queue)
end

------------------------------------------------------------------------------------------------------------ boot

function Cinematics.Init(c)
	ctx, State = c, c.State
	FXKit.SetState(State)
	Cam = c.Get("CameraController")
	PVC = c.Get("PetVisualController")
	RS = loadIn("Pets", "RevealStage")
	UI = loadIn("UI", "RevealUI")
	SM = loadIn("UI", "ScreenManager")
	CineUI = loadIn("UI", "CineUI")
	Impact = loadIn("UI", "Impact")
	Sets = loadIn("Cine", "Sets")
	BossFilm = loadIn("Cine", "BossFilm")
	RevealFilm = loadIn("Pets", "RevealFilm")
	CloudCover = loadIn("UI", "CloudCover")
	PenOffer = loadIn("UI", "PenOffer")
	local scenes = loadIn("Cine", "Scenes")
	if scenes and type(scenes.Install) == "function" then
		scenes.Install(Cinematics)
	end
	lp():SetAttribute("CineState", "")
end

function Cinematics.Start(c)
	local pg = lp():WaitForChild("PlayerGui", 10)
	if CineUI and pg then
		pcall(CineUI.Mount, pg, c.State)
	end
	if Sets then
		task.delay(20, Sets.Preload) -- after the hub and the loading screen are through
	end
	local glow = loadIn("Flight", "GodGlow")
	if glow then
		glow.Start(State)
	end
	local intro = loadIn("Cine", "FrostIntro") -- once a season: what Frostfall is
	if intro then
		intro.Start(State, Cinematics.IsPlaying)
	end
	task.delay(22, function() -- the Olympus Potion's bottle: it stands before the lens the moment it is bought
		local assets = ReplicatedStorage:FindFirstChild("Assets")
		local bottle = assets and assets:FindFirstChild("Props") and assets.Props:FindFirstChild("OlympusPotion")
		if bottle then
			FXKit.load({ bottle })
		end
	end)
	local function bought() -- what he has just bought comes at once, and he is back at the Shop after it
		for _, it in queue do
			if buying and defs[it.kind].Waits and it.born > buying then
				it.born = os.clock()
			end
		end
		buying = nil
	end
	MarketplaceService.PromptProductPurchaseFinished:Connect(bought)
	MarketplaceService.PromptGamePassPurchaseFinished:Connect(bought)
	State.Signals.Toast:Connect(function(kind, data) -- what hatched out of Winter Eggs; a bundle's pet
		if kind == "Reward" and type(data.Hatched) == "table" then
			Cinematics.Hatch(data.Hatched)
			return
		end
		if kind == "Reward" and data.Key == "OlympusPotion" then -- drunk where he stands, as the one for Snowflakes, once Roblox's window is gone
			task.spawn(function()
				while buying and os.clock() - buying < 120 do
					task.wait(0.2)
				end
				if State.FlightState == "Hub" and SM then
					SM.Close()
				end
				Cinematics.Offer("FrostBuy", { Id = "Olympus" })
			end)
			return
		end
		local b = kind == "Reward" and ShopConfig.Bundles[data.Key]
		if b and b.Pet then
			local tiles = {} -- what else is in it; the cash as the Shop shows it and MonetizationServer pays it
			if b.Wings then
				table.insert(tiles, { Color = Color3.fromHex("#8FDCFF"), Icon = "icon_wings", Text = "NEW WINGS" })
			end
			if b.Cash then
				local cash = EventsConfig.Gift(ShopConfig.CashPacks[b.Cash], tonumber(lp():GetAttribute("BestZone")) or 1, tonumber(lp():GetAttribute("PenPerSec")) or 0)
				table.insert(tiles, tile("Stardust", "+$" .. UITheme.fmtShort(cash), cash))
			end
			if b.TrainSeconds then
				table.insert(tiles, tile("Train", string.format("x2 TRAINING\n%d MIN", b.TrainSeconds / 60)))
			end
			Cinematics.Request("Bundle", { Title = string.upper(data.Text), Tiles = tiles, Pets = { { SpeciesId = b.Pet, Rarity = PetsConfig.ById[b.Pet].Rarity, SizeTier = "Normal", Scale = 1, MutMod = "None", IsNew = true } } })
		end
	end)
	if IS_STUDIO then
		lp():GetAttributeChangedSignal("QACine"):Connect(function()
			local v = lp():GetAttribute("QACine")
			if v == "skip" then
				Cinematics.Skip()
			elseif v == "abort" then
				Cinematics.Abort()
			elseif type(v) == "string" and v ~= "" then
				local ok, q = pcall(HttpService.JSONDecode, HttpService, v)
				if ok and type(q) == "table" and (q.Kind or q.Result or q.Toast) then
					if lp():GetAttribute("QAReduced") == true then -- this one with Reduce Shakes
						local was = State.Settings.ReducedMotion
						State.Settings.ReducedMotion = true
						State.Signals.SettingsChanged:Fire(State.Settings)
						Cinematics.Finished:Once(function()
							State.Settings.ReducedMotion = was
							State.Signals.SettingsChanged:Fire(State.Settings)
						end)
					end
					if q.Result then
						State.Signals.HubActionResult:Fire(q.Result, true, q.Info)
					elseif q.Toast then
						State.Toast("Reward", q.Toast)
					else
						print("[Cinematics] QACine", q.Kind, Cinematics.Request(q.Kind, q.Data or {}, { Toast = "QA toast" }))
					end
				else
					warn("[Cinematics] QACine is not JSON: " .. v)
				end
			end
		end)
	end
end

return Cinematics
