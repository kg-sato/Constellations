--!nocheck
-- Cine/Scenes (Day 12, docs/DAY12_PLAN.md B.3-B.7): the scenes Cinematics plays. Each def:
--   Weight "Scene" | "Pop", Seconds(data, full), SkipAfter, Hold, Pet (AutoSkip makes it brief), Reach / Spots (the
--   camera distance and the floor points the spot test needs, stage space), Reopen (window args after the scene),
--   Beats(st) the full scene, Settle(st) the end state at once (after a skip), Brief(st) the short form.
-- Stage space: feet at the origin, +Z toward the camera, +X the camera's right (st.at). Times are first values to film.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Config = ReplicatedStorage:WaitForChild("Config")
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local BodyPose = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose"))
local State = require(script.Parent.Parent:WaitForChild("ClientState"))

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

local function confetti(st, name, at, c1, c2, n, speed)
	st.burst(name .. "Paper", function()
		return R.confetti(n, c1, c2, speed or 30)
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
				st.cine.HideTitle() -- the odds take the title's place: kept, it covered the rarity word (Day 25)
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

-- Day 22 (owner: the wing upgrade was "really bad", plan it from a storyboard): "Wing Forge", 4.6 s full.
--   0.0-0.4  the world dims (colour + depth of field on the camera), a rear 3/4 shot; the old wings sag
--   0.4-1.0  they burst into cubes in the old tier's colours that swirl up round the body (the real model hidden)
--   1.0-1.8  lifted ~2 studs, arms out; the cubes spin faster and heat to the new colours; the camera orbits ~44 deg
--   1.8-2.4  the cubes land on the back and the new wings build: Inner, then Outer (Top, Mid, Bottom), each a flash
--   2.4      hitstop, cut to the front as the hero turns: one huge flap opens them wide, shockwave, light, title
--   2.4-3.6  two flaps, hover, land in a dust ring, cheer. Settle = the end state; Brief = the old colours fading
--            into the new ones and the title (Reduced Motion, repeats); calm (Low Effects) = no cubes, a colour fade.
-- The hero turns away rather than the camera going behind: findSpot clears only the stage's +Z side.
local Wings = { Weight = "Scene", SkipAfter = 1.0, Hold = 0.9 }
local SHATTER, FORGE, FLARE = 0.4, 1.85, 2.4
local FORGE_STEP, FADE_IN, CUBES = 0.075, 0.12, 28
local LAYER_I = { Top = 1, Mid = 2, Bottom = 3 }
local COOL = Color3.fromRGB(226, 232, 255)

function Wings.Seconds(_, full)
	return if full then 9.6 else 2.6 -- Day 22: the forge (2.4 s), the landing and the admire beats (WINGS_END 9.5)
end

function Wings.Reach()
	return 17 -- Day 22: the opening shot sits 17 studs back
end

function Wings.Spots()
	return { Vector3.new(0, 0, 3) }
end

-- the two Wing Forge body poses (degrees; RootDrop under 0 lifts the hips, -0.8 is about 2 studs)
do
	local function D(x, y, z)
		return Vector3.new(math.rad(x), math.rad(y or 0), math.rad(z or 0))
	end
	BodyPose.POSES.wingRise = { RootDrop = Vector3.new(-0.8, 0, 0), Waist = D(6), Neck = D(14), LArm = D(25, 0, -70), RArm = D(25, 0, 70),
		LElbow = D(15), RElbow = D(15), LLeg = D(-6, 0, -6), RLeg = D(-6, 0, 6), LKnee = D(-22), RKnee = D(-22) }
	BodyPose.POSES.wingPower = { RootDrop = Vector3.new(-0.85, 0, 0), Waist = D(12), Neck = D(22), LArm = D(-15, 0, -95), RArm = D(-15, 0, 95),
		LElbow = D(5), RElbow = D(5), LLeg = D(-10, 0, -8), RLeg = D(-10, 0, 8), LKnee = D(-30), RKnee = D(-30) }
end

local function ease01(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end

-- build order of a wing part: 1-3 Inner Top / Mid / Bottom, 4-6 Outer; a glow goes with its segment, the rest with 1
local function forgeGroup(p, model)
	local kind = p:GetAttribute("Kind")
	if kind == "glow" then
		local j = model:FindFirstChild(tostring(p:GetAttribute("JointParent")), true)
		if j and j:IsA("BasePart") then
			p, kind = j, j:GetAttribute("Kind")
		end
	end
	if kind ~= "segment" then
		return 1
	end
	return (if p:GetAttribute("Seg") == "Outer" then 3 else 0) + (LAYER_I[p:GetAttribute("Layer")] or 1)
end

-- the own wing model (HubServer's ConstellationWings: the NEW tier is already on when the scene starts) on a clock.
-- Full: tinted in the old colours until SHATTER, hidden while CUBES anchored cubes burst, swirl and fly back, shown
-- group by group from FORGE as they land. calm: no cubes, no camera effects; the tint fades to the new colours from
-- fadeAt over 0.8 s. Re-reads the model each frame (a late AttachWing swap). f.stop() / f.finish() restore it.
local function vivid(c)
	local h, s, v = c:ToHSV()
	return Color3.fromHSV(h, math.max(s, 0.55), math.max(v, 0.9))
end

local function wingForge(st, old, new, calm, fadeAt)
	local f = { t0 = os.clock() }
	local flashCol = vivid(new.Colors.Secondary)
	local rng = Random.new()
	local model, parts, fx, targets = false, {}, {}, {} -- false: the first collect() always builds the targets
	local cubes, holder, core, light, cc, dof = {}, nil, nil, nil, nil, nil
	local phi, shattered, shown, fxOff, flared, conn = 0, false, 0, false, false, nil

	local function torso()
		local char = Players.LocalPlayer.Character
		return char and (char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso"))
	end
	function f.centre()
		local t = torso()
		return if t then t.Position else st.at(0, 3, 0)
	end
	function f.back() -- between the shoulder blades (a torso's +Z is its back)
		local t = torso()
		return if t then t.CFrame * Vector3.new(0, 0.4, 0.8) else st.at(0, 3.4, 0.8)
	end
	local function targetPos(tg, fr)
		if tg.p then
			return tg.p.CFrame * (fr * tg.p.Size)
		end
		local t = torso()
		return if t then t.CFrame * (tg.off + fr) else st.at(tg.off.X, 3 + tg.off.Y, tg.off.Z)
	end
	local function restore()
		for _, w in parts do
			w.p.LocalTransparencyModifier = 0
			if w.color then
				w.p.Color, w.p.Material = w.color, w.mat
			end
		end
		for _, e in fx do
			e.x.Enabled = e.on
		end
	end
	local function collect(t)
		local char = Players.LocalPlayer.Character
		local m = char and char:FindFirstChild("ConstellationWings")
		if m == model then
			return
		end
		restore()
		model, parts, fx, targets = m, {}, {}, {}
		local loose = {}
		if m then
			for _, d in m:GetDescendants() do
				if d:IsA("BasePart") then
					local g = forgeGroup(d, m)
					local glow = d:GetAttribute("Kind") == "glow"
					local w = { p = d, g = g, at = FORGE + (g - 1) * FORGE_STEP, color = d.Color, mat = d.Material,
						tint = d.Color:Lerp(if glow or d.Material == Enum.Material.Neon then old.Colors.Secondary else old.Colors.Primary, 0.8) }
					table.insert(parts, w)
					if d.Transparency < 0.95 and not glow then
						table.insert(if d:GetAttribute("Kind") == "segment" then targets else loose, { p = d, g = g, tint = w.tint })
					end
					if calm or t < SHATTER then
						d.Color = w.tint
					end
				elseif d:IsA("Decal") and d.Parent and d.Parent:IsA("BasePart") then -- also a Texture: hidden with its part
					local g = forgeGroup(d.Parent, m)
					table.insert(parts, { p = d, g = g, at = FORGE + (g - 1) * FORGE_STEP })
				elseif d:IsA("Light") or d:IsA("ParticleEmitter") then
					table.insert(fx, { x = d, on = d.Enabled })
				end
			end
		end
		if #targets == 0 then -- wings without segments: their biggest parts; no wings: six points on the back
			table.sort(loose, function(a, b)
				return a.p.Size.Magnitude > b.p.Size.Magnitude
			end)
			for i = 1, math.min(6, #loose) do
				targets[i] = loose[i]
			end
			for i = #targets + 1, 6 do
				local side, u = if i % 2 == 0 then 1 else -1, ((i - 1) // 2) / 2
				targets[i] = { off = Vector3.new(side * (0.8 + u * 2.4), 0.5 - u * 0.6, 0.8), g = 1 + (i - 1) // 2, tint = old.Colors.Primary }
			end
		end
	end
	if not calm then
		holder = Instance.new("Folder")
		holder.Name = "CineWingForge"
		holder.Parent = workspace:FindFirstChild("CineFX") or workspace
		for k = 1, CUBES do
			local p = Instance.new("Part")
			p.Name = "ForgeCube"
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
			p.Material = Enum.Material.SmoothPlastic
			p.Transparency = 1
			p.Parent = holder
			-- Day 22 (owner QA: "a few loose white blocks"): two helix arms, hips to over the head, one turn each; arm 0 in
			-- the Primary colours, arm 1 in the Secondary, both saturated so pale tiers still read
			local arm, i = k % 2, (k - 1) // 2
			local u = i / (CUBES / 2 - 1)
			cubes[k] = { part = p, s = rng:NextNumber(0.42, 0.62), a = arm * math.pi + i * 0.45 + rng:NextNumber(-0.08, 0.08), u = u,
				r1 = 1.9 + u * 0.7, y1 = -2.2 + u * 4.6, r2 = 1.45 + u * 0.45, y2 = -1.7 + u * 3.4,
				fr = Vector3.new(rng:NextNumber(-0.35, 0.35), rng:NextNumber(-0.35, 0.35), rng:NextNumber(-0.3, 0.3)),
				lag = rng:NextNumber(0, 0.08), spin = rng:NextNumber(-6, 6),
				c0 = vivid(if arm == 0 then old.Colors.Primary else old.Colors.Secondary), c1 = vivid(if arm == 0 then new.Colors.Primary else new.Colors.Secondary) }
		end
		-- the forge's own light on the back, so the swirl lights the hero
		core = Instance.new("Part")
		core.Name = "ForgeCore"
		core.Anchored, core.CanCollide, core.CanTouch, core.CanQuery, core.Transparency = true, false, false, false, 1
		core.Size = Vector3.one * 0.2
		core.Parent = holder
		light = Instance.new("PointLight")
		light.Shadows, light.Range, light.Brightness = false, 11, 0
		light.Parent = core
		local cam = workspace.CurrentCamera
		cc = Instance.new("ColorCorrectionEffect")
		cc.Name = "CineWingForge"
		cc.Parent = cam
		dof = Instance.new("DepthOfFieldEffect")
		dof.Name = "CineWingForge"
		dof.FarIntensity, dof.NearIntensity, dof.FocusDistance, dof.InFocusRadius = 0, 0, 15, 9
		dof.Parent = cam
	end

	local function omega(t) -- the swirl's turn rate, rad/s
		if t < 1.0 then
			return 2.5 + 2.5 * (t - SHATTER) / (1.0 - SHATTER)
		end
		return 5 + 5 * math.clamp((t - 1.0) / 0.8, 0, 1) -- capped at 10: faster strobes the helix at 60 fps
	end

	local function step(dt)
		local t = os.clock() - f.t0
		collect(t)
		local heat = ease01((t - 1.0) / 0.8)
		if calm then
			local k = ease01((t - fadeAt) / 0.8)
			for _, w in parts do
				if w.tint then
					w.p.Color = w.tint:Lerp(w.color, k)
				end
			end
		else
			if cc and not flared then -- the world dims, then the forge's light tints it
				local dim = ease01(t / 0.35)
				cc.Brightness, cc.Contrast, cc.Saturation = -0.06 * dim, 0.1 * dim, -0.32 * dim
				cc.TintColor = WHITE:Lerp(COOL, dim):Lerp(WHITE:Lerp(new.Colors.Secondary, 0.18), heat)
				dof.FarIntensity = 0.35 * dim
			end
			if not shattered and t >= SHATTER then
				-- the burst: each cube starts on the old wing it comes from
				shattered = true
				local c = f.centre()
				for k, q in cubes do
					local tg = targets[(k - 1) % #targets + 1]
					q.home = targetPos(tg, q.fr)
					local out = q.home - c
					out = Vector3.new(out.X, 0, out.Z)
					q.pop = (if out.Magnitude > 0.05 then out.Unit else Vector3.zAxis) * 1.4 + Vector3.new(0, rng:NextNumber(0.3, 1.2), 0)
					q.last = q.home
					q.part.Transparency = 0
				end
				for _, w in parts do
					if w.color then
						w.p.Color = w.color -- hidden from here, so back to its own colours
					end
				end
			end
			local off = shattered and t < FORGE
			if off ~= fxOff then
				fxOff = off
				for _, e in fx do
					e.x.Enabled = e.on and not off
				end
			end
			for _, w in parts do
				local ltm = if t < SHATTER then 0 elseif t < w.at then 1 else math.max(0, 1 - (t - w.at) / FADE_IN)
				if w.p.LocalTransparencyModifier ~= ltm then
					w.p.LocalTransparencyModifier = ltm
				end
				-- Day 22 (owner QA: the flash boxes read as giant slabs): the segment itself glows, at its own size
				local k = (t - w.at) / 0.3
				if w.color and k >= 0 and not w.flashed then
					if k < 1 then
						w.p.Material = Enum.Material.Neon
						w.p.Color = flashCol:Lerp(w.color, ease01(k))
					else
						w.flashed = true
						w.p.Color, w.p.Material = w.color, w.mat
					end
				end
			end
			if shattered then
				phi += omega(t) * dt
				local c = f.centre()
				for k, q in cubes do
					local tg = targets[(k - 1) % #targets + 1]
					local arrive = FORGE + (tg.g - 1) * FORGE_STEP
					if t >= arrive then
						q.part.Transparency = 1
					else
						local r, a = q.r1 + (q.r2 - q.r1) * heat, q.a + phi
						local pos = c + Vector3.new(math.cos(a) * r, q.y1 + (q.y2 - q.y1) * heat, math.sin(a) * r)
						if t < SHATTER + 0.45 then
							pos = q.home:Lerp(pos, ease01((t - SHATTER) / 0.45)) + q.pop * math.sin(math.pi * math.min(1, (t - SHATTER) / 0.4))
						end
						local launch = arrive - 0.32 + q.lag
						if t > launch then
							local v = (t - launch) / (arrive - launch)
							pos = pos:Lerp(targetPos(tg, q.fr), v * v)
						end
						-- stretched along its motion: the cheap motion blur
						local vel = (pos - q.last) / math.max(dt, 1 / 240)
						q.last = pos
						local speed = vel.Magnitude
						local hk = ease01((t - 1.0 - 0.4 * q.u) / 0.45) -- the heat climbs the helix, so both colours show
						q.part.Size = Vector3.new(q.s, q.s, q.s + math.min(speed * 0.05, 1.4))
						q.part.CFrame = if speed > 0.5 then CFrame.lookAt(pos, pos + vel) * CFrame.Angles(0, 0, t * q.spin) else CFrame.new(pos)
						q.part.Color = q.c0:Lerp(q.c1, hk)
						if hk > 0.3 and q.part.Material ~= Enum.Material.Neon then
							q.part.Material = Enum.Material.Neon
						end
					end
				end
				-- each build group lands with a rising chime
				while shown < 6 and t >= FORGE + shown * FORGE_STEP do
					shown += 1
					local any = false
					for _, tg in targets do
						if tg.g == shown then
							any = true
						end
					end
					if any then
						st.sfx("PickupChime", { Volume = 0.3, Pitch = 0.9 + shown * 0.08 })
					end
				end
			end
			core.CFrame = CFrame.new(f.back())
			light.Color = old.Colors.Secondary:Lerp(new.Colors.Secondary, heat)
			light.Brightness = if t < FORGE then 3 * heat else 3 * (1 - ease01((t - FORGE) / 0.5))
		end
		if t > (if calm then fadeAt + 0.85 else 2.6) then
			f.stop()
		end
	end

	-- the cubes, the light and the wing model's tint / hiding end; the camera effects stay for the flare's fade
	function f.stop()
		if conn then
			conn:Disconnect()
			conn = nil
			restore()
			if holder then
				holder:Destroy()
			end
		end
	end
	function f.finish()
		f.stop()
		for _, x in { cc, dof } do
			x:Destroy()
		end
	end
	-- 2.4: the world flashes bright, then comes back to its own colours; the background comes into focus
	function f.flare()
		if not cc or flared then
			return
		end
		flared = true
		cc.Brightness, cc.Saturation, cc.TintColor = 0.3, 0.3, WHITE
		TweenService:Create(cc, TweenInfo.new(1.0, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Brightness = 0, Contrast = 0, Saturation = 0 }):Play()
		TweenService:Create(dof, TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { FarIntensity = 0 }):Play()
	end

	conn = RunService.RenderStepped:Connect(function(dt)
		local ok, err = pcall(step, dt)
		if not ok then
			warn("[Cine] Wing Forge: " .. tostring(err))
			f.stop()
		end
	end)
	st.own(function()
		f.finish()
	end)
	return f
end

------------------------------------------------------------------------------------------------------------ Wings: admire
-- Day 22 (owner: the stats were "not unique enough ... far too lazy"): after the flare the hero lands and admires the
-- new wings, and the three stats arrive one by one, each with its own card and reveal (beat list: docs/storyboards/
-- 4-hub.json, board "wings-forge"):
--   3.35 A  close 3/4 shot on the left: the head turns and tilts down to the left wing, which stretches out and flexes
--           slowly; the SPEED card pops beside it, speed streaks whip past, the number counts up old > new
--   4.85 B  cut to the right: the head turns right, the right hand reaches back to the feathers, the wing folds and opens;
--           the body lifts into a short hover on two soft flaps; the FLIGHT card's bar fills from the old to the new time
--   6.45 C  wide low shot: the hero turns round (160 deg, the camera orbits the rest) and looks back over the shoulder
--           at the wings; one huge flap and a shockwave; the WING POWER card slams in with a punch
--   8.05 D  whip turn to the camera, wings wide, cheer, landing; the title returns and the three cards line up under it
local ADMIRE_A, ADMIRE_B, ADMIRE_C, ADMIRE_D, WINGS_END = 3.35, 4.85, 6.45, 8.05, 9.5
local STAT_ICON = { "icon_speed", "icon_stamina", "icon_wingpower" }
local ROW_X, ROW_Y = { 0.25, 0.5, 0.75 }, 0.37

-- the admire poses (degrees; Neck / Waist Y + turns the head to the hero's left, X - tilts it down)
do
	local function D(x, y, z)
		return Vector3.new(math.rad(x), math.rad(y or 0), math.rad(z or 0))
	end
	local P = BodyPose.POSES
	P.lookLeftWing = { Waist = D(-4, 22), Neck = D(-24, 52, 8), LArm = D(10, 0, -30), RArm = D(6, 0, 10), LElbow = D(22), RElbow = D(14), LKnee = D(-4), RKnee = D(-4) }
	P.touchWing = { Waist = D(-2, -26), Neck = D(-16, -56, -6), RArm = D(-35, 0, 60), RElbow = D(45), LArm = D(8, 0, -12), LElbow = D(14), LKnee = D(-4), RKnee = D(-4) }
	P.hoverLift = { RootDrop = Vector3.new(-0.55, 0, 0), Waist = D(4, -10), Neck = D(-12, -34), LArm = D(15, 0, -50), RArm = D(15, 0, 50),
		LElbow = D(18), RElbow = D(18), LLeg = D(-4, 0, -5), RLeg = D(-4, 0, 5), LKnee = D(-25), RKnee = D(-18) }
	P.lookOverShoulder = { RootDrop = Vector3.new(-0.55, 0, 0), Waist = D(2, -30), Neck = D(6, -68), LArm = D(10, 0, -42), RArm = D(10, 0, 42),
		LElbow = D(20), RElbow = D(20), LKnee = D(-25), RKnee = D(-18) }
end

-- one wing's extra bend on top of WingMotion: WingMotion writes the joints' Transform, this turns their C0, so the two
-- add up. fn(t) -> inner flap, inner sweep, outer flap, outer sweep (degrees). Left / right is read off the rig in the
-- world. Returns tip() (a point just outside that wing's tip, for its card) and stop() (the C0s come back).
local function wingBend(st, left, seconds, fn)
	local char = Players.LocalPlayer.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local model = char and char:FindFirstChild("ConstellationWings")
	local joints, tipPart, far = {}, nil, -1
	if root and model then
		for _, d in model:GetDescendants() do
			if d:IsA("Motor6D") and d.Name == "Seg" and d.Part1 then
				local rel = d.Part1.Position - root.Position
				if (rel:Dot(root.CFrame.RightVector) < 0) == left then
					local side = d.Part1:GetAttribute("Side")
					local outer = d.Part1:GetAttribute("Seg") == "Outer"
					table.insert(joints, { m = d, c0 = d.C0, outer = outer, side = if typeof(side) == "number" then side else (if d.C0.Position.X >= 0 then 1 else -1) })
					if outer and rel.Magnitude > far then
						tipPart, far = d.Part1, rel.Magnitude
					end
				end
			end
		end
	end
	local function tip()
		local s = if left then -1 else 1
		if tipPart and tipPart.Parent and root then
			return tipPart.Position + root.CFrame.RightVector * (1.4 * s) + Vector3.yAxis * 0.8
		end
		return if root then root.CFrame * Vector3.new(3.2 * s, 1.6, 0.6) else st.at(3.2 * s, 4.5, 0)
	end
	local t0, conn = os.clock(), nil
	local function stop()
		if conn then
			conn:Disconnect()
			conn = nil
			for _, j in joints do
				j.m.C0 = j.c0
			end
		end
	end
	if #joints > 0 and not st.calm then
		conn = RunService.RenderStepped:Connect(function()
			local t = os.clock() - t0
			if t > seconds or not st.alive() then
				stop()
				return
			end
			local fi, si, fo, so = fn(t)
			for _, j in joints do
				local fl = if j.outer then fo else fi
				local sw = if j.outer then so else si
				j.m.C0 = j.c0 * CFrame.Angles(0, -j.side * math.rad(sw), 0) * CFrame.Angles(0, 0, j.side * math.rad(fl))
			end
		end)
		st.own(stop)
	end
	return tip, stop
end

-- 0 -> 1 in `rise` seconds, back to 0 over the last `rise` seconds of `seconds`
local function envelope(t, seconds, rise)
	return ease01(t / rise) * (1 - ease01((t - (seconds - rise)) / rise))
end

-- turn the avatar over `seconds` to face stage direction deg (0 = the camera's side, +Z), the short way round
local function turnTo(st, deg, seconds)
	local char = Players.LocalPlayer.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if not root then
		return
	end
	local look = root.CFrame.LookVector
	local want = st.origin:VectorToWorldSpace(Vector3.new(math.sin(math.rad(deg)), 0, math.cos(math.rad(deg))))
	local a0 = math.atan2(look.X, look.Z)
	local d = (math.atan2(want.X, want.Z) - a0 + math.pi) % (2 * math.pi) - math.pi
	local t0, conn = os.clock(), nil
	conn = RunService.PreSimulation:Connect(function()
		local u = ease01((os.clock() - t0) / seconds)
		local a = a0 + d * u
		if root.Parent then
			root.CFrame = CFrame.lookAt(root.Position, root.Position + Vector3.new(math.sin(a), 0, math.cos(a)))
		end
		if u >= 1 or not st.alive() then
			conn:Disconnect()
		end
	end)
	st.own(conn)
end

local function statInfo(tier)
	local a, b = WingsConfig.List[tier - 1] or WingsConfig.List[1], WingsConfig.List[tier] or WingsConfig.List[2]
	return {
		{ Label = "SPEED", From = a.Speed, To = b.Speed, Text = function(v)
			return string.format("%d", math.round(v))
		end },
		{ Label = "FLIGHT TIME", From = a.StaminaSeconds, To = b.StaminaSeconds, Max = WingsConfig.List[#WingsConfig.List].StaminaSeconds, Text = function(v)
			return string.format("%.1fs", v)
		end },
		{ Label = "WING POWER", From = a.WingPowerMult, To = b.WingPowerMult, Solo = true, Text = function(v)
			return "x" .. (string.format("%.1f", v):gsub("%.0$", ""))
		end },
	}
end

-- the three stat cards (TSR look: tilted, the icon breaking out of the frame, a fill in the tier's own colours, slow
-- rays behind, gradient numbers). Own ScreenGui over CineUI. deck.show(i, at), deck.count(i, s), deck.dock(i, slot),
-- deck.row(stagger), deck.follow(i, worldFn), deck.streaks(i), deck.slam(i, at)
local function statDeck(st, def)
	local c1, c2 = def.Colors.Primary, def.Colors.Secondary
	local deck = { cards = {} }
	local pg = Players.LocalPlayer:FindFirstChildOfClass("PlayerGui")
	local gui = Instance.new("ScreenGui")
	gui.Name = "CineWingStats"
	gui.ResetOnSpawn, gui.IgnoreGuiInset, gui.DisplayOrder = false, true, 51
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.Parent = pg
	st.own(gui)
	deck.gui = gui
	local raysId, ease = UITheme.image("ui_rays"), TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
	for i, info in statInfo(st.data.Tier or 0) do
		local holder = UITheme.frame(gui, { Name = "Stat" .. i, Size = UDim2.fromScale(0.24, 0.15), Transparency = 1, ZIndex = 1, Visible = false })
		holder.Rotation = if i == 2 then 3 else -4
		UITheme.aspect(holder, 2.6)
		local scale = Instance.new("UIScale")
		scale.Name = "PopScale"
		scale.Parent = holder
		if raysId then
			local rays = Instance.new("ImageLabel")
			rays.Name = "Rays"
			rays.BackgroundTransparency, rays.Image, rays.ImageColor3, rays.ImageTransparency = 1, raysId, c2, 0.5
			rays.AnchorPoint = Vector2.new(0.5, 0.5)
			rays.Position = UDim2.fromScale(0.13, 0.45)
			rays.SizeConstraint = Enum.SizeConstraint.RelativeYY
			rays.Size = UDim2.fromScale(2.3, 2.3)
			rays.ZIndex = 1
			rays.Parent = holder
			if not st.calm then
				TweenService:Create(rays, TweenInfo.new(9, Enum.EasingStyle.Linear, Enum.EasingDirection.In, -1), { Rotation = 360 }):Play()
			end
		end
		local card = UITheme.frame(holder, { Name = "Card", ZIndex = 2 })
		UITheme.corner(card, 0.22)
		UITheme.gradient(card, { UITheme.shade(c1, -0.45), UITheme.shade(c2, -0.62) }, 100)
		UITheme.stroke(card, 0.05, UITheme.shade(c2, 0.3), Enum.ApplyStrokeMode.Border)
		local iconId = UITheme.asset(STAT_ICON[i])
		if iconId then
			local ic = Instance.new("ImageLabel")
			ic.Name = "Icon"
			ic.BackgroundTransparency, ic.Image = 1, iconId
			ic.AnchorPoint = Vector2.new(0.5, 0.5)
			ic.Position = UDim2.fromScale(0.15, 0.45)
			ic.SizeConstraint = Enum.SizeConstraint.RelativeYY
			ic.Size = UDim2.fromScale(1.3, 1.3)
			ic.ZIndex = 4
			ic.Parent = card
		end
		UITheme.label(card, { Name = "Label", Text = info.Label, Position = UDim2.fromScale(0.635, 0.24), Size = UDim2.fromScale(0.64, 0.3), Color = UITheme.shade(c2, 0.55), ZIndex = 4, Stroke = 0.14 })
		local value = UITheme.label(card, { Name = "Value", Text = info.Text(if info.Solo then info.To else info.From), Position = UDim2.fromScale(0.635, if info.Max then 0.58 else 0.64),
			Size = UDim2.fromScale(0.7, if info.Max then 0.38 else 0.46), ZIndex = 4, Stroke = 0.15 })
		local g = Instance.new("UIGradient")
		g.Rotation, g.Color = 90, ColorSequence.new(WHITE, UITheme.shade(c2, 0.2))
		g.Parent = value
		local fill = nil
		if info.Max then
			local track = UITheme.frame(card, { Name = "Bar", Position = UDim2.fromScale(0.635, 0.87), Size = UDim2.fromScale(0.62, 0.12), Color = UITheme.Colors.CharcoalDeep, ZIndex = 4 })
			UITheme.corner(track, 0.5)
			fill = UITheme.frame(track, { Name = "Fill", Anchor = Vector2.new(0, 0.5), AnchorReason = "the bar fills from the left",
				Position = UDim2.fromScale(0, 0.5), Size = UDim2.fromScale(info.From / info.Max, 1), ZIndex = 5 })
			UITheme.corner(fill, 0.5)
			UITheme.gradient(fill, { c1, c2 }, 0)
		end
		deck.cards[i] = { holder = holder, scale = scale, value = value, fill = fill, info = info }
	end

	function deck.show(i, at, from)
		local c = deck.cards[i]
		c.holder.Position, c.holder.Visible = at or c.holder.Position, true
		UITheme.pop(c.holder, from or 0.35, 0.32)
		st.sfx("RevealPop", { Volume = 0.4, Pitch = 0.95 + 0.1 * i })
	end
	-- old > new counting up over s seconds (the flight bar fills with it), a tick on each sixth
	function deck.count(i, s)
		local c = deck.cards[i]
		local info = c.info
		task.spawn(function()
			local t0, last = os.clock(), -1
			while c.holder.Parent do
				local u = math.clamp((os.clock() - t0) / s, 0, 1)
				local v = info.From + (info.To - info.From) * (1 - (1 - u) ^ 3)
				c.value.Text = if info.Solo then info.Text(info.To) else info.Text(info.From) .. " > " .. info.Text(v)
				if c.fill then
					c.fill.Size = UDim2.fromScale(math.clamp(v / info.Max, 0, 1), 1)
				end
				local k = math.floor(u * 6)
				if k ~= last and u < 1 then
					last = k
					st.sfx("TimingTick", { Volume = 0.25, Pitch = 1.1 + 0.08 * k })
				end
				if u >= 1 then
					break
				end
				task.wait()
			end
		end)
	end
	-- keep card i beside a moving world point (clamped inside the safe frame) until it docks or lines up
	function deck.follow(i, worldFn)
		local c = deck.cards[i]
		local function place()
			local cam = workspace.CurrentCamera
			local p = worldFn()
			if cam and p then
				local v = cam:WorldToViewportPoint(p)
				local vs = cam.ViewportSize
				c.holder.Position = UDim2.fromScale(math.clamp(v.X / vs.X, 0.16, 0.84), math.clamp(v.Y / vs.Y, 0.24, 0.76))
			end
		end
		place()
		local conn
		conn = RunService.RenderStepped:Connect(function()
			if c.free or not c.holder.Parent then
				conn:Disconnect()
				return
			end
			place()
		end)
		st.own(conn)
	end
	-- the cards shrink away with the title
	function deck.hide()
		for _, c in deck.cards do
			c.free = true
			TweenService:Create(c.scale, TweenInfo.new(0.25, Enum.EasingStyle.Back, Enum.EasingDirection.In), { Scale = 0 }):Play()
		end
	end
	-- a card that has had its beat waits small at the top right (beat B's wing card sits on the left)
	function deck.dock(i, slot)
		local c = deck.cards[i]
		c.free = true
		TweenService:Create(c.holder, ease, { Position = UDim2.fromScale(0.86, 0.22 + 0.12 * slot) }):Play()
		TweenService:Create(c.scale, ease, { Scale = 0.7 }):Play()
	end
	-- every shown card flies to the row under the title
	function deck.row(stagger)
		for i, c in deck.cards do
			c.free = true
			local function go()
				if not c.holder.Parent then
					return
				end
				if not c.holder.Visible then
					deck.show(i, UDim2.fromScale(ROW_X[i], ROW_Y))
				end
				TweenService:Create(c.holder, ease, { Position = UDim2.fromScale(ROW_X[i], ROW_Y), Rotation = if i == 2 then 2 else -3 }):Play()
				TweenService:Create(c.scale, ease, { Scale = 1 }):Play()
			end
			if stagger > 0 then
				task.delay(stagger * (i - 1), go)
			else
				go()
			end
		end
	end
	-- speed lines whip past the card, left to right
	function deck.streaks(i)
		if st.calm then
			return
		end
		local c = deck.cards[i]
		for k = 1, 7 do
			task.delay(0.04 * k, function()
				if not c.holder.Parent then
					return
				end
				local p, dy = c.holder.Position, (k - 4) * 0.028
				local s = UITheme.frame(gui, { Name = "Streak", Size = UDim2.fromScale(0.2, 0.007), Color = if k % 2 == 0 then WHITE else c2, Transparency = 0.1, ZIndex = 3 })
				UITheme.corner(s, 0.5)
				s.Position = p + UDim2.fromScale(-0.24, dy)
				TweenService:Create(s, TweenInfo.new(0.24, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = p + UDim2.fromScale(0.26, dy), BackgroundTransparency = 1 }):Play()
				task.delay(0.26, s.Destroy, s)
			end)
		end
	end
	-- the card drops in from 2.6x and lands with a punch
	function deck.slam(i, at)
		local c = deck.cards[i]
		c.free = true
		c.holder.Position, c.holder.Visible, c.holder.Rotation = at, true, -14
		if st.calm then
			c.scale.Scale, c.holder.Rotation = 1, -4
			return
		end
		c.scale.Scale = 2.6
		TweenService:Create(c.scale, TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 1 }):Play()
		TweenService:Create(c.holder, TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Rotation = -4 }):Play()
		task.delay(0.15, function()
			if c.holder.Parent then
				UITheme.pop(c.holder, 1.14, 0.22)
				pcall(st.cine.Burst, at, c2, 16)
			end
		end)
	end
	return deck
end

local function wingTitle(st)
	local def = WingsConfig.List[st.data.Tier or 0]
	st.cine.Title({ Line1 = "NEW WINGS!", Line2 = string.upper(st.data.Name or (def and def.Name) or ""),
		Pair = if def then { UITheme.shade(def.Colors.Primary, 0.3), def.Colors.Secondary } else nil })
end

local function flapSound(tier)
	return if tier == 4 then "WingJet" elseif tier == 5 then "WingCrystal" else "WingFlap"
end

-- one hard downstroke now: WingMotion's "train" mode keys off State.TrainFlapAt (as Flap Training and the tumble do)
local function flap(st, amp)
	State.TrainFlapAt, State.TrainAmp = os.clock(), amp
	st.wings("train")
end

function Wings.Beats(st)
	local tier = st.data.Tier or 0
	local def = WingsConfig.List[tier] or WingsConfig.List[2]
	local old = WingsConfig.List[tier - 1] or WingsConfig.List[1]
	local c1, c2 = def.Colors.Primary, def.Colors.Secondary
	local f = wingForge(st, old, def, st.calm, 1.0)
	st.forge = f
	st.own(function()
		State.TrainFlapAt, State.TrainAmp = nil, nil
	end)
	local function at(s) -- false = stop now; every beat keys off the forge's clock, so waits never drift
		return st.wait(s - (os.clock() - f.t0))
	end
	-- 1. 0.0-0.4: the world dims; from behind, the old wings sag (owner QA: a tuck swept them into the lens)
	st.face(st.at(0, 0, -10))
	st.shot({ Focus = st.at(0, 0, 0), Yaw = 38, D = 17, H = 5.2, L = 3.4, F = 55, R = 5 })
	st.wings("lie")
	st.sfx("Charge")
	if not at(0.22) then
		return
	end
	st.pose("crouch", 0.35)
	if not at(SHATTER) then
		return
	end
	-- 2. 0.4-1.0: they burst into cubes of the old colours that swirl up round the body (wingForge moves them)
	st.mark("shatter")
	st.burst("WingShatter", function()
		return FXKit.layers(R.cubes(12, 16, 0.7), R.twinkles(6))
	end, CFrame.new(f.back()), old.Colors.Primary, 1)
	FXKit.pulse(f.back(), old.Colors.Secondary, 14, 0.4)
	st.sfx("CloudShatter")
	st.shake(0.35, 0.25)
	if not at(0.7) then
		return
	end
	st.sfx("DiveWhoosh", { Volume = 0.45 })
	if not at(1.0) then
		return
	end
	-- 3. 1.0-1.8: lifted, arms out; the cubes spin faster and heat up; the camera orbits round to the back
	st.mark("rise")
	st.pose("wingRise", 0.8)
	st.shot({ Focus = st.at(0, 0, 0), Keep = true, D = 14, H = 4.8, L = 4.4, F = 54, R = 2.2, O = -0.75 })
	pcall(st.rs.Summon, st.at(0, 0.1, 0), 6, c1, 1.6)
	if not at(1.4) then
		return
	end
	pcall(st.rs.Implode, f.back(), 6, c2, 0.45, (st.at(0, 0, 10) - st.origin.Position).Unit)
	if not at(1.55) then
		return
	end
	st.wings("charge") -- the hidden segments spread and tremble, so the cubes land where the new wings will stand
	if not at(1.8) then
		return
	end
	-- 4. 1.8-2.4: the cubes land on the back and the new wings build segment by segment (wingForge)
	st.mark("forge")
	st.shot({ Focus = st.at(0, 0, 0), Keep = true, D = 15, H = 5, L = 4.6, F = 54, R = 2.5, O = -0.3 })
	if not at(FLARE) then
		return
	end
	-- 5. 2.4: hitstop; cut to a low front shot as the hero turns; one huge downstroke, then held wide open (flare)
	st.mark("flare")
	st.face(st.at(0, 0, 10))
	st.shot({ Focus = st.at(0, 0, 0), Yaw = 10, D = 10, H = 2.4, L = 4.6, F = 52, Snap = true })
	st.hitstop(0.07)
	flap(st, 1.5)
	st.pose("wingPower", 0.12)
	f.flare()
	st.punch(66, 0.25)
	st.burst("WingUnlock", wingLayers, CFrame.new(f.centre()), c1, 1)
	confetti(st, "Wing", st.at(0, 5, 0), c1, c2, 14, 14) -- Day 22 (owner QA): at speed 30 the papers reached the close camera as big flat slabs
	FXKit.pillar(CFrame.lookAt(st.at(0, -1, -1.5), st.at(0, 60, -1.5)), c1, 50, 9, 1.6)
	st.ui.Flash(c2, 0.25)
	FXKit.kick(0.8, 0.5, c1)
	FXKit.pulse(f.centre(), c2, 30, 0.7)
	st.shake(1.0, 0.35)
	st.sfx("Fanfare")
	st.sfx("WingFlapBig")
	wingTitle(st) -- the name only: the stats get their own beats below
	local deck = statDeck(st, def)
	st.deck = deck
	if not at(FLARE + 0.1) then
		return
	end
	st.shot({ Focus = st.at(0, 0, 0), Yaw = 10, D = 15, H = 4.2, L = 4, F = 60, R = 3, O = 0.1 }) -- the pull back
	if not at(2.62) then
		return
	end
	st.wings("flare")
	if not at(2.95) then
		return
	end
	-- 6. 2.95-3.2: down into a landing crouch, a dust ring
	st.pose("crouch", 0.25)
	st.wings("hover")
	if not at(3.2) then
		return
	end
	st.mark("land")
	st.burst("WingLand", poofLayers, CFrame.new(st.at(0, 0.15, 0)), c1, 1.2)
	st.sfx("BodyThud", { Volume = 0.35 })
	st.shake(0.3, 0.2)
	st.cine.HideTitle()
	if not at(ADMIRE_A) then
		return
	end
	-- A. the left wing and SPEED
	st.mark("admireL")
	st.pose("lookLeftWing", 0.45)
	st.shot({ Focus = st.at(1, 0, -0.3), Yaw = 58, D = 9, H = 4.6, L = 3.9, F = 50, R = 3.2 })
	local tipL = wingBend(st, true, 1.45, function(t)
		local e, flex = envelope(t, 1.45, 0.35), math.sin(math.pi * 2 * t / 1.1)
		return e * (18 + 9 * flex), e * -24, e * (12 + 13 * math.sin(math.pi * 2 * (t - 0.12) / 1.1)), e * -18
	end)
	st.sfx("WingFlap", { Volume = 0.2, Pitch = 0.8 })
	if not at(ADMIRE_A + 0.4) then
		return
	end
	deck.follow(1, tipL)
	deck.show(1)
	deck.streaks(1)
	deck.count(1, 0.75)
	st.sfx("LaunchWhoosh", { Volume = 0.45 })
	if not at(ADMIRE_B) then
		return
	end
	-- B. the right wing and FLIGHT TIME
	st.mark("admireR")
	deck.dock(1, 0)
	st.pose("touchWing", 0.4)
	st.shot({ Focus = st.at(-1, 0, -0.3), Yaw = -58, D = 9, H = 4.6, L = 3.9, F = 50, R = 3.5, Snap = true })
	local tipR = wingBend(st, false, 1.2, function(t)
		local e = envelope(t, 1.2, 0.2)
		local inner = if t < 0.45 then 50 * ease01(t / 0.45) else 50 - 75 * ease01((t - 0.45) / 0.35)
		local outer = if t < 0.53 then 40 * ease01((t - 0.08) / 0.45) else 40 - 60 * ease01((t - 0.53) / 0.35)
		return e * 6, e * inner, e * 4, e * outer
	end)
	if not at(ADMIRE_B + 0.45) then
		return
	end
	st.sfx("WingFlap", { Volume = 0.25, Pitch = 1.15 }) -- the feathers brushed
	if not at(ADMIRE_B + 0.85) then
		return
	end
	st.pose("hoverLift", 0.5)
	st.shot({ Focus = st.at(-1, 0, -0.3), Keep = true, D = 9.5, H = 4.8, L = 4.8, F = 52, R = 2 })
	flap(st, 0.7)
	st.sfx(flapSound(tier), { Volume = 0.25 })
	deck.follow(2, tipR)
	deck.show(2)
	deck.count(2, 0.8)
	st.sfx("RingChime", { Volume = 0.35 })
	if not at(ADMIRE_B + 1.2) then
		return
	end
	flap(st, 0.6)
	st.sfx(flapSound(tier), { Volume = 0.2 })
	if not at(ADMIRE_C) then
		return
	end
	-- C. turn round, look back over the shoulder; one huge flap and WING POWER
	st.mark("power")
	deck.dock(2, 1)
	st.wings("hover")
	st.pose("lookOverShoulder", 0.6)
	turnTo(st, 160, 1.1)
	st.shot({ Focus = st.at(0, 0, 0), Yaw = 12, D = 14, H = 1.2, L = 4.2, F = 58, R = 2.2, O = -0.4 })
	if not at(ADMIRE_C + 1.15) then
		return
	end
	st.hitstop(0.05)
	flap(st, 1.6)
	st.burst("WingUnlock", wingLayers, CFrame.new(f.centre()), c2, 0.8)
	FXKit.pulse(f.centre(), c2, 26, 0.5)
	st.punch(70, 0.22)
	st.shake(0.9, 0.3)
	st.sfx("WingFlapBig")
	st.sfx("LandingBoom", { Volume = 0.55 })
	deck.slam(3, UDim2.fromScale(0.5, 0.3))
	if not at(ADMIRE_C + 1.4) then
		return
	end
	st.wings("flare")
	if not at(ADMIRE_D) then
		return
	end
	-- D. face the camera, wings wide, cheer; the title and the three cards in a row
	st.mark("row")
	turnTo(st, 0, 0.3)
	st.pose("cheer", 0.3)
	st.shot({ Focus = st.at(0, 0, 0), Yaw = 0, D = 14, H = 3.8, L = 4.6, F = 56, R = 3 })
	wingTitle(st)
	deck.row(0.08)
	st.sfx("Fanfare", { Volume = 0.5 })
	if not at(ADMIRE_D + 0.3) then
		return
	end
	st.burst("WingLand", poofLayers, CFrame.new(st.at(0, 0.15, 0)), c1, 1.2)
	confetti(st, "Wing", st.at(0, 5, 0), c1, c2, 10, 14)
	if not at(ADMIRE_D + 0.55) then
		return
	end
	st.wings("hover")
	if not at(WINGS_END - 0.3) then
		return
	end
	st.cine.HideTitle()
	deck.hide()
	at(WINGS_END)
end

-- the end state at once: the wings shown, the hero facing the camera, the title and the three cards in their row
function Wings.Settle(st)
	if st.forge then
		st.forge.finish()
	end
	if st.deck then
		st.deck.gui:Destroy()
	end
	if st.full then
		st.face(st.at(0, 0, 10))
	end
	st.shot({ Focus = st.at(0, 0, 0), Yaw = 0, D = 14, H = 3.8, L = 4.6, F = 56, R = 6 })
	st.wings("hover")
	st.pose("cheer", 0.1)
	wingTitle(st)
	st.deck = statDeck(st, WingsConfig.List[st.data.Tier or 0] or WingsConfig.List[2])
	for i, c in st.deck.cards do
		c.value.Text = if c.info.Solo then c.info.Text(c.info.To) else c.info.Text(c.info.From) .. " > " .. c.info.Text(c.info.To)
		if c.fill then
			c.fill.Size = UDim2.fromScale(math.clamp(c.info.To / c.info.Max, 0, 1), 1)
		end
		c.holder.Position, c.holder.Visible = UDim2.fromScale(ROW_X[i], ROW_Y), true
	end
end

-- Reduced Motion and quick repeats: no camera, no cubes; the wings fade from the old colours into the new ones and the
-- three cards arrive one by one in their row, counting quickly
function Wings.Brief(st)
	local tier = st.data.Tier or 0
	local def = WingsConfig.List[tier] or WingsConfig.List[2]
	st.forge = wingForge(st, WingsConfig.List[tier - 1] or WingsConfig.List[1], def, true, 0.3)
	st.burst("WingUnlock", wingLayers, CFrame.new(st.at(0, 0.2, 0)), def.Colors.Primary, 0.5)
	wingTitle(st)
	local deck = statDeck(st, def)
	st.deck = deck
	for i = 1, 3 do
		if not st.wait(0.25) then
			return
		end
		deck.show(i, UDim2.fromScale(ROW_X[i], ROW_Y), 0.6)
		deck.count(i, 0.35)
	end
	if st.wait(1.6) then
		st.cine.HideTitle()
		deck.hide()
		st.wait(0.25)
	end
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
		table.insert(chips, "+$" .. UITheme.fmtShort(st.data.Stardust))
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
