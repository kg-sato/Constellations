--!nocheck
-- Cine/Scenes (Day 12, docs/DAY12_PLAN.md B.3-B.7): the scenes Cinematics plays. Each def:
--   Weight "Scene" | "Pop", Seconds(data, full), SkipAfter, Hold, Pet (AutoSkip makes it brief), Reach / Spots (the
--   camera distance and the floor points the spot test needs, stage space), Reopen (window args after the scene),
--   Beats(st) the full scene, Settle(st) the end state at once (after a skip), Brief(st) the short form.
-- Stage space: feet at the origin, +Z toward the camera, +X the camera's right (st.at). Times are first values to film.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = ReplicatedStorage:WaitForChild("Config")
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))

local Scenes = {}
local R = FXKit.recipe
local hex = Color3.fromHex
local WHITE = Color3.new(1, 1, 1)
local GOLD = hex("#FFC93A")
local UP = Vector3.yAxis

local function rarityColor(r)
	local d = PetsConfig.Rarities[r or ""]
	return if d then d.Color else WHITE
end

local function petWidth(rp)
	local fp = PetsConfig.Footprint and PetsConfig.Footprint[rp.SpeciesId] or 3
	local scale = tonumber(rp.Scale) or (PetsConfig.Sizes[rp.SizeTier or "Normal"] or PetsConfig.Sizes.Normal).Scale
	return math.clamp(fp * scale, 1.5, 14)
end

local function rpOf(speciesId, sizeTier, mutMod)
	local def = PetsConfig.Get(speciesId)
	local size = PetsConfig.Sizes[sizeTier or "Normal"] or PetsConfig.Sizes.Normal
	return { Uid = "", SpeciesId = speciesId, Rarity = def and def.Rarity or "Common", SizeTier = sizeTier or "Normal", Scale = size.Scale, MutMod = mutMod or "None" }
end

local function floorY(st, p)
	return st.origin.Position.Y
end

-- a walking reveal pet standing on the stage floor at stage point (x, z), facing the avatar
local function standPet(st, rp, x, z)
	local p = st.at(x, 0, z)
	local feet = st.origin.Position
	local cf = CFrame.lookAt(p, Vector3.new(feet.X, p.Y, feet.Z))
	local m = st.pvc.SpawnAerialPet(rp, cf, 0, { Walk = true, GroundY = p.Y })
	return m, p
end

-- bursts ------------------------------------------------------------------------------------------------------------

local function poofLayers()
	return FXKit.layers(R.smoke(6, 4), R.twinkles(6), R.ring(1.5, 7, 0.3, true))
end

local function unboxLayers()
	return FXKit.layers(R.impact(14), R.cubes(16, 34, 1.1), R.ring(3, 26, 0.45, true), R.embers(18, 36), R.stars(10, 26))
end

local function slamLayers()
	return FXKit.layers(R.impact(12), R.ring(4, 34, 0.45, true), R.cubes(16, 30, 1), R.embers(20, 34), R.smoke(6, 7))
end

local function wingLayers()
	return FXKit.layers(R.impact(16), R.ring(6, 44, 0.5, true), R.embers(24, 40), R.stars(14, 30), R.twinkles(10))
end

local function stampLayers()
	return FXKit.layers(R.impact(18), R.ring(4, 40, 0.55, true), R.stars(16, 28), R.twinkles(10))
end

local function confetti(st, name, at, c1, c2, n)
	st.burst(name .. "Paper", function()
		return R.confetti(n, c1, c2, 30)
	end, CFrame.new(at), nil, 1)
end

-- the box: 8 client parts (body, lid, ribbons, bow), parked under the stage and owned by the run
local SKINS = { Gift = { hex("#C24BFF"), hex("#FFD34A") }, Grand = { hex("#FFC93A"), hex("#EE4A5E") } }
local function buildBox(st, skin)
	local cols = SKINS[skin] or SKINS.Gift
	local model = Instance.new("Model")
	model.Name = "CineGiftBox"
	local function part(name, size, off, color)
		local p = Instance.new("Part")
		p.Name = name
		p.Size = size
		p.Color = color
		p.Material = Enum.Material.SmoothPlastic
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p:SetAttribute("Off", off)
		p.Parent = model
		return p
	end
	local body = part("Body", Vector3.new(3.2, 2.4, 3.2), Vector3.new(0, 1.2, 0), cols[1])
	part("RibbonA", Vector3.new(0.55, 2.42, 3.22), Vector3.new(0, 1.2, 0), cols[2])
	part("RibbonB", Vector3.new(3.22, 2.42, 0.55), Vector3.new(0, 1.2, 0), cols[2])
	local lid = Instance.new("Model")
	lid.Name = "Lid"
	lid.Parent = model
	local function lidPart(name, size, off, color)
		local p = part(name, size, off, color)
		p.Parent = lid
		return p
	end
	lidPart("Top", Vector3.new(3.5, 0.7, 3.5), Vector3.new(0, 2.75, 0), UITheme.shade(cols[1], 0.12))
	lidPart("LidA", Vector3.new(0.56, 0.72, 3.52), Vector3.new(0, 2.75, 0), cols[2])
	lidPart("LidB", Vector3.new(3.52, 0.72, 0.56), Vector3.new(0, 2.75, 0), cols[2])
	lidPart("BowL", Vector3.new(0.9, 0.7, 0.7), Vector3.new(-0.5, 3.45, 0), cols[2])
	lidPart("BowR", Vector3.new(0.9, 0.7, 0.7), Vector3.new(0.5, 3.45, 0), cols[2])
	model.PrimaryPart = body
	model.Parent = workspace:FindFirstChild("CineFX") or workspace
	st.own(model)
	local glow = Instance.new("PointLight")
	glow.Brightness, glow.Range, glow.Shadows = 0, 10, false
	glow.Color = GOLD
	glow.Parent = body
	return { model = model, lid = lid, body = body, glow = glow, cols = cols }
end

local function placeBox(box, cf, lidCf)
	for _, p in box.model:GetDescendants() do
		if p:IsA("BasePart") then
			local off = p:GetAttribute("Off")
			local base = if p:IsDescendantOf(box.lid) and lidCf then lidCf else cf
			p.CFrame = base * CFrame.new(off)
		end
	end
end

local function fadeBox(box, seconds)
	for _, p in box.model:GetDescendants() do
		if p:IsA("BasePart") then
			TweenService:Create(p, TweenInfo.new(seconds), { Transparency = 1, Size = p.Size * 0.3 }):Play()
		end
	end
end

------------------------------------------------------------------------------------------------------------ Unbox

local Unbox = { Weight = "Scene", SkipAfter = 1.0, Hold = 1.0, Pet = true, Reopen = true }

function Unbox.Seconds(data, full)
	local n = math.min(#(data.Pets or {}), 3)
	return if full then 4.4 + 0.9 * math.max(0, n - 1) else 2.4
end

function Unbox.Reach()
	return 16
end

function Unbox.Spots(data)
	local w = petWidth((data.Pets or {})[1] or rpOf("SkyChick"))
	return { Vector3.new(2.6 + w / 2, 0, 1.5) }
end

local function sortedPets(data)
	local pets = {}
	for i, p in data.Pets or {} do
		if i <= 3 and type(p) == "table" and type(p.SpeciesId) == "string" then
			table.insert(pets, p)
		end
	end
	table.sort(pets, function(a, b) -- rarest last
		local ta = (PetsConfig.Rarities[a.Rarity] or { Tier = 0 }).Tier
		local tb = (PetsConfig.Rarities[b.Rarity] or { Tier = 0 }).Tier
		return ta < tb
	end)
	return pets
end

local function chipsOf(data)
	local out = {}
	for _, t in data.Tiles or {} do
		table.insert(out, t.Text)
	end
	return out
end

function Unbox.Beats(st)
	local data = st.data
	local pets = sortedPets(data)
	if #pets == 0 then
		return
	end
	local w = petWidth(pets[#pets])
	local B = st.at(2.6 + w / 2, 0, 1.5)
	st.face(B)
	st.shot({ Focus = st.at(1.3 + w / 4, 0, 0.7), Yaw = 20, D = 15, H = 4, L = 2.2, F = 56, R = 5 })
	st.cine.Title({ Line1 = data.Title or "GIFT!", Line2 = if data.Skin == "Grand" then "THE STREAK PAYS OFF" else "THANKS FOR PLAYING!" })
	local box = buildBox(st, data.Skin)
	local face = CFrame.lookAt(B, Vector3.new(st.origin.Position.X, B.Y, st.origin.Position.Z))
	-- drop 14 studs, land at 0.5, one bounce
	local t0 = os.clock()
	while os.clock() - t0 < 0.35 do
		local u = (os.clock() - t0) / 0.35
		placeBox(box, face + UP * (14 * (1 - u * u)))
		if not st.wait(0) then
			return
		end
	end
	placeBox(box, face)
	st.mark("land")
	st.sfx("BodyThud")
	st.shake(0.5, 0.2)
	st.burst("Poof", poofLayers, CFrame.new(B), box.cols[1], 1)
	st.pose("greetLow", 0.3)
	if not st.wait(0.25) then
		return
	end
	-- three rocks, the light leaks: gold twice, then the rarity colour (the tell)
	local tell = rarityColor(pets[#pets].Rarity)
	st.shot({ Focus = B + UP * 1.5, Yaw = 20, D = 11.5, H = 3.6, L = 1.2, F = 50, R = 1.2 })
	for i, deg in { 5, 8, 12 } do
		local c = if i == 3 then tell else GOLD
		box.glow.Color = c
		TweenService:Create(box.glow, TweenInfo.new(0.12), { Brightness = 1 + i }):Play()
		local tilt = (if i % 2 == 1 then 1 else -1) * math.rad(deg)
		placeBox(box, face * CFrame.Angles(0, 0, tilt))
		st.burst("Twinkle", function()
			return FXKit.layers(R.twinkles(6))
		end, CFrame.new(B + UP * 2.8), c, 1)
		st.sfx("RevealPop", { Volume = 0.4, Pitch = 0.85 + 0.15 * i })
		if not st.wait(0.15) then
			return
		end
		placeBox(box, face)
		if not st.wait(if i == 3 then 0.15 else 0.12) then
			return
		end
	end
	-- burst open
	st.mark("open")
	st.hitstop(0.06)
	local lidCf = face
	local lt0 = os.clock()
	task.spawn(function()
		while st.alive() and os.clock() - lt0 < 0.5 do
			local u = (os.clock() - lt0) / 0.5
			placeBox(box, face, lidCf * CFrame.new(0, 9 * u, 0) * CFrame.Angles(u * 4, u * 6, 0))
			task.wait()
		end
	end)
	fadeBox(box, 0.4)
	st.punch(58, 0.12)
	st.burst("Unbox", unboxLayers, CFrame.new(B + UP * 1.5), tell, 1)
	confetti(st, "Unbox", B + UP * 2, box.cols[1], box.cols[2], 22)
	st.ui.Flash(tell, 0.25)
	st.shake(1.0, 0.3)
	FXKit.pulse(B + UP * 3, tell, 22, 0.5)
	local tier = (PetsConfig.Rarities[pets[#pets].Rarity] or { Tier = 1 }).Tier
	if tier >= 5 then
		FXKit.kick(0.6, 0.4, tell)
	end
	local set = (PetsConfig.Rarities[pets[#pets].Rarity] or { Reveal = "Pop" }).Reveal -- Day 17: by reveal set, not tier number
	st.sfx(if set == "Blackout" then "RevealSecret" elseif set == "DarkOrbit" then "RevealMythic" elseif set == "GoldBeam" then "RevealLegendary" else "RevealPop", { Pitch = if tier == 4 then 0.9 else 1 })
	-- the pets hop out, rarest last
	local toCam = (st.at(0, 0, 10) - st.origin.Position).Unit
	local models = {}
	local climb = 0.6
	for i, rp in pets do
		local x = 2.6 + w / 2 + (i - (#pets + 1) / 2) * (w * 0.9)
		local m = standPet(st, rp, x, 1.5)
		if m then
			table.insert(models, m)
			st.pvc.SetRevealPose(m, "hop")
			st.pvc.RevealArrive(m, toCam, 2.2)
			if i == #pets then -- no orbit: it swung the avatar in front of the pet
				st.shot({ Focus = st.at(x * 0.6, 0, 1.5) + UP * (0.4 * w), Yaw = 12, D = 1.5 * w + 9, H = 3.5, L = 0.4 * w, F = 56, R = 5 })
				-- Day 13: the slow exponential climb of the odds (RevealUI.OddsSeconds)
				climb = if st.ui.OddsSeconds then st.ui.OddsSeconds(rp.OneIn, rp) else 0.6
				st.ui.ShowOdds(rp, 0.5, climb)
			end
		end
		if i < #pets and not st.wait(0.12) then -- Day 13 (owner: "revealed in parallel"): they all hop out together
			return
		end
	end
	if not st.wait(climb + 0.45) then
		return
	end
	st.pose("greetHigh", 0.3)
	st.ui.HideOdds(0.3)
	local rarestFirst = {}
	for i = #pets, 1, -1 do
		table.insert(rarestFirst, pets[i])
	end
	if st.ui.ShowPets then
		st.ui.ShowPets(rarestFirst)
	else
		st.ui.ShowPet(pets[#pets], 1, 1)
	end
	st.sfx("RevealPop", { Volume = 0.4 })
	if not st.wait(0.3) then
		return
	end
	for _, m in models do
		st.pvc.PlayPetTrick(m)
	end
	local chips = chipsOf(data)
	if #chips > 0 then
		st.cine.Title({ Line1 = data.Title or "GIFT!", Chips = chips })
	end
	if not st.wait(1.3 + (if tier >= 5 then 0.8 else 0)) then
		return
	end
	st.cine.HideTitle()
	st.wait(0.5)
end

function Unbox.Settle(st)
	local pets = sortedPets(st.data)
	if #pets == 0 then
		return
	end
	local w = petWidth(pets[#pets])
	for i, rp in pets do
		local x = 2.6 + w / 2 + (i - (#pets + 1) / 2) * (w * 0.9)
		if st.full then
			standPet(st, rp, x, 1.5)
		end
	end
	st.ui.ShowPet(pets[#pets], 1, 1)
	st.cine.Title({ Line1 = st.data.Title or "GIFT!", Chips = chipsOf(st.data) })
end

function Unbox.Brief(st)
	local pets = sortedPets(st.data)
	local tiles = table.clone(st.data.Tiles or {})
	for _, rp in pets do
		local def = PetsConfig.Get(rp.SpeciesId)
		table.insert(tiles, 1, { Icon = "icon_pets", Color = rarityColor(rp.Rarity), Text = string.upper((def and def.Name) or rp.SpeciesId) })
	end
	st.cine.Pop({ Title = st.data.Title or "GIFT!", Icon = if st.data.Skin == "Grand" then "icon_chest" else "icon_gift", Tiles = tiles }, { Calm = st.calm, Alive = st.alive })
end

------------------------------------------------------------------------------------------------------------ Wings

local Wings = { Weight = "Scene", SkipAfter = 1.0, Hold = 0.9 }

function Wings.Seconds(_, full)
	return if full then 4.6 else 2.2
end

function Wings.Reach()
	return 14
end

function Wings.Spots()
	return { Vector3.new(0, 0, 3) }
end

local function wingChips(tier)
	local a, b = WingsConfig.List[tier - 1], WingsConfig.List[tier]
	if not (a and b) then
		return {}
	end
	return {
		string.format("SPEED %d > %d", a.Speed, b.Speed),
		string.format("FLIGHT %.1fs > %.1fs", a.StaminaSeconds, b.StaminaSeconds),
		string.format("x%s WING POWER", tostring(b.WingPowerMult)),
	}
end

local function wingTitle(st)
	local def = WingsConfig.List[st.data.Tier or 0]
	st.cine.Title({ Line1 = "NEW WINGS!", Line2 = string.upper(st.data.Name or (def and def.Name) or ""), Chips = wingChips(st.data.Tier or 0),
		Pair = if def then { UITheme.shade(def.Colors.Primary, 0.3), def.Colors.Secondary } else nil, ChipColor = def and def.Colors.Secondary })
end

function Wings.Beats(st)
	local def = WingsConfig.List[st.data.Tier or 0] or WingsConfig.List[2]
	local c1, c2 = def.Colors.Primary, def.Colors.Secondary
	st.face(st.at(0, 0, 10))
	st.shot({ Focus = st.at(0, 0, 0), Yaw = 28, D = 13, H = 3.4, L = 3.0, F = 58, R = 5 })
	st.wings("ride")
	if not st.wait(0.35) then
		return
	end
	-- the cocoon: crouch, light pulled onto the back, a circle turning under the feet
	st.pose("crouch", 0.4)
	st.shot({ Focus = st.at(0, 0, 0), Yaw = 28, D = 10.5, H = 3, L = 3, F = 52, R = 1.2 })
	st.shake(0.25, 0.9)
	st.sfx("Charge")
	pcall(st.rs.Implode, st.at(0, 3, -1), 7, c2, 0.95, (st.at(0, 0, 10) - st.origin.Position).Unit)
	pcall(st.rs.Summon, st.at(0, 0.1, 0), 7, c1, 1.4)
	for _ = 1, 4 do
		st.burst("WingGather", function()
			return FXKit.layers(R.twinkles(4))
		end, CFrame.new(st.at(0, 3, -0.8)), c2, 1)
		if not st.wait(0.24) then
			return
		end
	end
	-- the flare
	st.mark("flare")
	st.hitstop(0.06)
	st.wings("flare")
	st.pose("cheer", 0.15)
	st.punch(62, 0.15)
	st.shot({ Focus = st.at(0, 0, 0), Yaw = 28, D = 15.5, H = 4.6, L = 3.4, F = 60, O = 0.2, R = 6 })
	st.burst("WingUnlock", wingLayers, CFrame.new(st.at(0, 0.2, 0)), c1, 1)
	confetti(st, "Wing", st.at(0, 4, 0), c1, c2, 14)
	FXKit.pillar(CFrame.lookAt(st.at(0, -1, -1.5), st.at(0, 60, -1.5)), c1, 50, 9, 1.6)
	st.ui.Flash(c1, 0.25)
	FXKit.kick(0.7, 0.45, c1)
	FXKit.pulse(st.at(0, 4, 0), c1, 26, 0.6)
	st.shake(1.0, 0.35)
	st.sfx("Fanfare")
	st.sfx("WingFlapBig")
	wingTitle(st)
	if not st.wait(0.8) then
		return
	end
	st.wings("shake")
	st.sfx(if (st.data.Tier or 0) == 4 then "WingJet" elseif (st.data.Tier or 0) == 5 then "WingCrystal" else "WingFlap")
	st.burst("WingShed", function()
		return FXKit.layers(R.stars(8, 14), R.twinkles(6))
	end, CFrame.new(st.at(0, 4, -0.8)), c2, 1)
	if not st.wait(0.9) then
		return
	end
	st.wings("hover")
	st.pose("stand", 0.4)
	if not st.wait(0.9) then
		return
	end
	st.cine.HideTitle()
	st.wait(0.6)
end

function Wings.Settle(st)
	st.wings("hover")
	st.pose("cheer", 0.1)
	wingTitle(st)
end

function Wings.Brief(st)
	local def = WingsConfig.List[st.data.Tier or 0] or WingsConfig.List[2]
	st.burst("WingUnlock", wingLayers, CFrame.new(st.at(0, 0.2, 0)), def.Colors.Primary, 0.5)
	wingTitle(st)
	st.wait(2.2)
	st.cine.HideTitle()
end

------------------------------------------------------------------------------------------------------------ Merge

local Merge = { Weight = "Scene", SkipAfter = 0.8, Hold = 0.9 }

-- Day 17: nine sizes; the top three get the longer pull, the bigger shake and the light pillar the old Colossal had
local function bigMerge(data): boolean
	local s = PetsConfig.Sizes[data.SizeTier or ""]
	return s ~= nil and s.Rank >= 7
end

function Merge.Seconds(data, full)
	return if not full then 2.2 elseif bigMerge(data) then 4.2 else 3.4
end

local function mergeGeom(data)
	local big = rpOf(data.SpeciesId, data.SizeTier, data.MutMod)
	local small = rpOf(data.SpeciesId, if PetsConfig.Sizes[data.From or ""] then data.From else "Normal", data.MutMod)
	local w, ws = petWidth(big), petWidth(small)
	return big, small, w, ws
end

function Merge.Reach(data)
	local _, _, w = mergeGeom(data)
	return 9 + 1.3 * w
end

function Merge.Spots(data)
	local _, _, w = mergeGeom(data)
	return { Vector3.new(3 + 0.6 * w, 0, 2) }
end

function Merge.Reopen(data)
	return { Select = data.Uid }
end

local function mergeTitle(st)
	local def = PetsConfig.Get(st.data.SpeciesId)
	local size = PetsConfig.Sizes[st.data.SizeTier or ""] or PetsConfig.Sizes.Massive
	local pair = size.Pair
	st.cine.Title({ Line1 = "MERGED!", Line2 = string.upper((st.data.SizeTier or "") .. " " .. ((def and def.Name) or "")), Chips = { "x" .. size.IncomeMult .. " INCOME" }, Pair = pair })
end

function Merge.Beats(st)
	local big, small, w, ws = mergeGeom(st.data)
	local color = rarityColor(big.Rarity)
	local fx, fz = 3 + 0.6 * w, 2
	local F = st.at(fx, 0, fz)
	local r = 0.75 * ws + 2
	st.face(F)
	st.shot({ Focus = F, Yaw = 15, D = 9 + 1.3 * w, H = 4, L = 0.4 * w, F = 55, R = 5 })
	local three = {}
	for i = 1, 3 do
		local a = math.rad(90 + 120 * (i - 1))
		local m = standPet(st, small, fx + math.cos(a) * r, fz + math.sin(a) * r)
		if m then
			table.insert(three, { m = m, a = a })
		end
		st.burst("Poof", poofLayers, CFrame.new(st.at(fx + math.cos(a) * r, 0, fz + math.sin(a) * r)), color, 0.7)
		st.sfx("RevealPop", { Pitch = 1 + 0.12 * (i - 1), Volume = 0.45 })
		if not st.wait(0.1) then
			return
		end
	end
	if not st.wait(0.15) then
		return
	end
	for _, p in three do
		st.pvc.SetRevealPose(p.m, "hop")
	end
	if not st.wait(0.05) then
		return
	end
	-- the pull: round the swirl and in
	st.shot({ Focus = F, Yaw = 15, D = 0.8 * (9 + 1.3 * w), H = 3.6, L = 0.4 * w, F = 50, R = 1.2 })
	st.shake(0.3, 1.0)
	st.sfx("Whirl")
	pcall(st.rs.Implode, F + UP * (0.5 * w), 1.6 * r, color, 1.0, (st.at(0, 0, 10) - st.origin.Position).Unit)
	pcall(st.rs.Summon, F + UP * 0.1, r, color, 1.6)
	local pull = if bigMerge(st.data) then 1.8 else 1.0
	local t0 = os.clock()
	while os.clock() - t0 < pull do
		local u = (os.clock() - t0) / pull
		local e = u * u
		for _, p in three do
			local a = p.a + e * math.pi * 2 * 1.25
			local rr = r * (1 - 0.7 * e)
			local pos = st.at(fx + math.cos(a) * rr, 0.5 * w * e, fz + math.sin(a) * rr)
			st.pvc.MoveRevealPet(p.m, CFrame.lookAt(pos, Vector3.new(F.X, pos.Y, F.Z)))
		end
		if not st.wait(0) then
			return
		end
	end
	-- the slam
	st.mark("slam")
	st.hitstop(0.07)
	for _, p in three do
		if p.m.Parent then
			p.m:Destroy()
		end
	end
	local m = standPet(st, big, fx, fz)
	if m then
		st.pvc.SetRevealPose(m, "hop")
		st.pvc.RevealArrive(m, (st.at(0, 0, 10) - st.origin.Position).Unit, 1.5)
	end
	st.punch(60, 0.12)
	st.shot({ Focus = F + UP * (0.3 * w), Yaw = 15, D = 8 + 1.5 * w, H = 4, L = 0.4 * w, F = 56, O = 0.4, R = 6 })
	st.burst("MergeSlam", slamLayers, CFrame.new(F + UP * 0.3), color, math.clamp(w / 5, 0.8, 2))
	confetti(st, "Merge", F + UP * w * 0.5, color, WHITE, 12)
	st.ui.Flash(color, 0.3)
	st.shake(if bigMerge(st.data) then 1.8 else 1.4, 0.4)
	FXKit.pulse(F + UP * 3, color, 24, 0.5)
	FXKit.kick(0.5, 0.35, color)
	if bigMerge(st.data) then
		FXKit.pillar(CFrame.lookAt(F - UP, F + UP * 70), color, 60, 12, 1.4)
	end
	st.sfx("LandingBoom")
	if not st.wait(0.15) then
		return
	end
	mergeTitle(st)
	if not st.wait(0.3) then
		return
	end
	if m then
		st.pvc.PlayPetTrick(m)
	end
	st.pose("cheer", 0.25)
	st.pvc.PlayRevealBurst(F + UP * 0.5 * w, big.Rarity)
	st.sfx("RevealPop", { Volume = 0.5 })
	if not st.wait(0.95) then
		return
	end
	st.cine.HideTitle()
	st.wait(0.5)
end

function Merge.Settle(st)
	local big, _, w = mergeGeom(st.data)
	if st.full then
		standPet(st, big, 3 + 0.6 * w, 2)
	end
	mergeTitle(st)
end

function Merge.Brief(st)
	local big = mergeGeom(st.data)
	st.burst("MergeSlam", slamLayers, CFrame.new(st.at(2.5, 0.3, 1)), rarityColor(big.Rarity), 0.5)
	mergeTitle(st)
	st.wait(2.2)
	st.cine.HideTitle()
end

------------------------------------------------------------------------------------------------------------ Index

local Index = { Weight = "Scene", SkipAfter = 1.0, Hold = 1.0 }

local function zonePets(zoneId)
	local list = {}
	for _, d in PetsConfig.List do
		if d.Section == zoneId then
			table.insert(list, rpOf(d.Id, "Normal", "None"))
		end
	end
	table.sort(list, function(a, b)
		return (PetsConfig.Rarities[a.Rarity] or { Tier = 0 }).Tier < (PetsConfig.Rarities[b.Rarity] or { Tier = 0 }).Tier
	end)
	return list
end

local function arcRadius(pets)
	local sum = 0
	for _, rp in pets do
		sum += petWidth(rp)
	end
	return math.max(7, (sum + 4.5) / 3.14)
end

function Index.Seconds(_, full)
	return if full then 4.6 else 2.2
end

function Index.Reach(data)
	return 14 + arcRadius(zonePets(data.ZoneId or 1))
end

function Index.Spots(data)
	local rr = arcRadius(zonePets(data.ZoneId or 1))
	local out = {}
	for _, deg in { -60, -20, 20, 60 } do
		local a = math.rad(deg)
		table.insert(out, Vector3.new(math.sin(a) * rr, 0, -math.cos(a) * rr))
	end
	return out
end

function Index.Reopen(data)
	return { ZoneId = data.ZoneId }
end

local function indexTitle(st)
	local z = ZonesConfig.Get(st.data.ZoneId or 1)
	local reward = if st.data.Reward == "Pedestal" then "+1 PEN SPACE" else string.format("+%d%% SPEED", EventsConfig.IndexReward.SpeedPct)
	local chips = { reward }
	if (st.data.Stardust or 0) > 0 then
		table.insert(chips, "+" .. UITheme.fmtShort(st.data.Stardust) .. " STARDUST")
	end
	local acc = z and z.Colors.Accent or GOLD
	st.cine.Title({ Line1 = string.upper((z and z.Name or "SECTION") .. " COMPLETE!"), Line2 = "4 / 4 PETS", Chips = chips, Pair = { UITheme.shade(acc, 0.35), acc }, ChipColor = acc })
end

function Index.Beats(st)
	local z = ZonesConfig.Get(st.data.ZoneId or 1)
	local acc = z and z.Colors.Accent or GOLD
	local trim = z and z.Colors.GroundTrim or WHITE
	local pets = zonePets(st.data.ZoneId or 1)
	local rr = arcRadius(pets)
	st.face(st.at(0, 0, 10))
	st.shot({ Focus = st.at(0, 0, -rr * 0.4), Yaw = 0, D = 14 + rr, H = 5, L = 2.5, F = 58, R = 5 })
	pcall(st.rs.Summon, st.at(0, 0.1, 0), 0.9 * rr, acc, 3.8)
	st.sfx("WakeChime")
	if not st.wait(0.5) then
		return
	end
	local models = {}
	st.shot({ Focus = st.at(0, 0, -rr * 0.4), Yaw = 0, D = 12 + rr, H = 5, L = 2.5, F = 56, R = 1 })
	for i, rp in pets do
		local a = math.rad(({ -60, -20, 20, 60 })[i] or 0)
		local x, zz = math.sin(a) * rr, -math.cos(a) * rr
		local m = standPet(st, rp, x, zz)
		if m then
			table.insert(models, m)
			st.pvc.SetRevealPose(m, "hop")
		end
		st.burst("Poof", poofLayers, CFrame.new(st.at(x, 0, zz)), acc, 0.7)
		st.pvc.PlayRevealBurst(st.at(x, 1, zz), rp.Rarity)
		st.sfx("RevealPop", { Pitch = 1 + 0.1 * (i - 1), Volume = 0.45 })
		if not st.wait(0.3) then
			return
		end
	end
	if not st.wait(0.2) then
		return
	end
	st.mark("stamp")
	st.pose("cheer", 0.2)
	st.punch(62, 0.15)
	st.shot({ Focus = st.at(0, 0, -rr * 0.4), Yaw = 0, D = 15 + rr, H = 5, L = 2.5, F = 58, O = 0.3, R = 5 })
	st.burst("Stamp", stampLayers, CFrame.new(st.at(0, 0.2, 0)), acc, 1)
	confetti(st, "Index", st.at(0, 5, 0), acc, trim, 30)
	pcall(st.rs.GodRays, st.at(0, 2, 0), -st.origin.LookVector, acc, 2.2)
	st.ui.Flash(acc, 0.25)
	st.shake(1.0, 0.3)
	FXKit.kick(0.6, 0.4, acc)
	st.sfx("Fanfare")
	indexTitle(st)
	if not st.wait(0.4) then
		return
	end
	for _, m in models do
		st.pvc.PlayPetTrick(m)
		if not st.wait(0.15) then
			return
		end
	end
	if not st.wait(1.2) then
		return
	end
	st.cine.HideTitle()
	st.wait(0.6)
end

function Index.Settle(st)
	if st.full then
		local pets = zonePets(st.data.ZoneId or 1)
		local rr = arcRadius(pets)
		for i, rp in pets do
			local a = math.rad(({ -60, -20, 20, 60 })[i] or 0)
			standPet(st, rp, math.sin(a) * rr, -math.cos(a) * rr)
		end
	end
	indexTitle(st)
end

function Index.Brief(st)
	local z = ZonesConfig.Get(st.data.ZoneId or 1)
	st.burst("Stamp", stampLayers, CFrame.new(st.at(0, 0.2, 0)), z and z.Colors.Accent or GOLD, 0.5)
	indexTitle(st)
	st.wait(2.2)
	st.cine.HideTitle()
end

------------------------------------------------------------------------------------------------------------ Pop

local Pop = { Weight = "Pop", SkipAfter = 0.5 }
function Pop.Seconds(data)
	return 2.4 + 0.5 * math.max(0, math.min(#(data.Tiles or {}), 4) - 1)
end

function Scenes.Install(cine)
	cine.Register("Unbox", Unbox)
	cine.Register("Wings", Wings)
	cine.Register("Merge", Merge)
	cine.Register("Index", Index)
	cine.Register("Pop", Pop)
end

return Scenes
