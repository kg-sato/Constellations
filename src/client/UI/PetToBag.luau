--!nocheck
-- PetToBag (owner, 2026-12-22: "After the tutorial / after every round, there should be soemthing that highlights / drifts to
-- the pets ... a visual queue of the pet going into your bag / pets menu"): a pet that joined the save (a rescue, a gift, a
-- daily) hops up from the foot of the screen as soon as the hub HUD stands, looks about and dives into the Pets button. The
-- button gulps it and glows until a window is opened. When the tutorial ends the button glows too.
-- Four ways in, by turns (2026-12-24, owner: "all unique, non repetitive so that its never boring"): that hop; on a small cloud of
-- its own; rolled up like a ball; round a loop in the air. All of them take the same time.
--   Mount(playerGui, { State, Cell = () -> the Pets button's frame, Ready = () -> the hub HUD stands and nothing covers it })
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local PetToBag = {}

local MOST = 3 -- pets that fly, the rarest; the others are in the bag already
local APART = 0.32 -- seconds between two of them
local HOP, LOOK, DIVE = 0.42, 0.5, 0.52 -- seconds of the three parts
local TALL = 0.33 -- a pet's picture, share of the screen's height
local GLOW_SECONDS = 14

local gui, o = nil, nil
local known = nil -- the uids already seen; nil until the save is here
local queue = {}
local busy = false
local glowToken = 0
local turns = math.random(0, 3)

local function reduced()
	return UITheme.Motion ~= nil and UITheme.Motion.reduced == true
end

local function rarity(name)
	return PetsConfig.Rarities[name or ""] or PetsConfig.Rarities.Common
end

local function smooth(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end

local function shot(name)
	local cell = o.Cell()
	if not cell or cell.AbsoluteSize.X <= 0 then
		return nil
	end
	local size = gui.AbsoluteSize
	local at = (cell.AbsolutePosition + cell.AbsoluteSize / 2 - gui.AbsolutePosition) / size
	return at, cell.AbsoluteSize.Y / size.Y, cell, size.X / size.Y
end

local function sfx(key, opts)
	o.State.PlaySfx(key, opts)
end

-- the button's own light, breathing, until a window opens or its time is up
local function glow(color)
	local _, _, cell = shot()
	if not cell then
		return
	end
	glowToken += 1
	local token = glowToken
	local old = cell:FindFirstChild("BagGlow")
	if old then
		old:Destroy()
	end
	local g = UITheme.glow(cell, UDim2.fromScale(0.5, 0.48), UDim2.fromScale(2.1, 2.1), color, 0.85, 1)
	if not g then
		return
	end
	g.Name = "BagGlow"
	local breath = if reduced() then nil else TweenService:Create(g, TweenInfo.new(0.7, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { ImageTransparency = 0.62 })
	if breath then
		breath:Play()
	end
	task.spawn(function()
		local t0 = os.clock()
		while token == glowToken and g.Parent and os.clock() - t0 < GLOW_SECONDS and Players.LocalPlayer:GetAttribute("UIModalOpen") ~= true do
			task.wait(0.2)
		end
		if g.Parent then
			if breath then
				breath:Cancel()
			end
			TweenService:Create(g, TweenInfo.new(0.3), { ImageTransparency = 1 }):Play()
			task.delay(0.35, function()
				g:Destroy()
			end)
		end
	end)
end

-- what flies out of the button when a pet lands in it
local function burst(at, tall, color)
	local rng = Random.new()
	for i = 1, 12 do
		local star = i % 3 ~= 0
		local id = UITheme.image(if star then "vfx_star4" else "vfx_feather")
		if id then
			local p = Instance.new("ImageLabel")
			p.Name, p.Image, p.BackgroundTransparency, p.AnchorPoint, p.ZIndex = "Bit", id, 1, Vector2.new(0.5, 0.5), 6
			p.SizeConstraint = Enum.SizeConstraint.RelativeYY
			p.ImageColor3 = if star then color:Lerp(Color3.new(1, 1, 1), 0.35) else Color3.new(1, 1, 1)
			p.Position = UDim2.fromScale(at.X, at.Y)
			local s = tall * rng:NextNumber(0.2, 0.38)
			p.Size, p.Rotation = UDim2.fromScale(s, s), rng:NextNumber(-60, 60)
			p.Parent = gui
			local a, far = i / 12 * 2 * math.pi + rng:NextNumber(-0.2, 0.2), tall * rng:NextNumber(0.9, 1.5)
			local ratio = gui.AbsoluteSize.X / gui.AbsoluteSize.Y
			TweenService:Create(p, TweenInfo.new(0.55, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = UDim2.fromScale(at.X + math.cos(a) * far / ratio, at.Y + math.sin(a) * far),
				Rotation = p.Rotation + rng:NextNumber(-140, 140) }):Play()
			TweenService:Create(p, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 0.25), { ImageTransparency = 1, Size = UDim2.fromScale(s * 0.3, s * 0.3) }):Play()
			task.delay(0.6, function()
				p:Destroy()
			end)
		end
	end
end

-- the button swallows it: a squash that springs back
local function gulp(cell)
	local sc = cell:FindFirstChild("GulpScale")
	if not sc then
		sc = Instance.new("UIScale")
		sc.Name = "GulpScale"
		sc.Parent = cell
	end
	UITheme.spring.set(sc, 1, 7)
end

-- Each way tells where the pet is after t seconds: its place, its width and height, its turn, how far into the button it is (0 to 1);
-- `from` is where it stops to be looked at, `at` and `tall` the button. extra = a picture of the way's own, which it moves itself
local STAY, LENGTH = HOP + LOOK, HOP + LOOK + DIVE
local function dive(t, from, up, at, tall) -- along a bow into the button
	local u = (t - STAY) / DIVE
	local e = u * u * (2.2 - 1.2 * u)
	return from:Lerp(up, e):Lerp(up:Lerp(at, e), e), TALL + (tall * 0.62 - TALL) * smooth(e), e
end
local WAYS = {
	{ Foot = 0.6, Path = function(t, from, at, tall)
		if t < HOP then -- a jump out of the screen's foot, a little past its place and back
			local u = t / HOP
			local y = 1.2 + (from.Y - 1.2) * (1 - (1 - u) ^ 3) - 0.06 * math.sin(math.pi * u)
			return Vector2.new(from.X, y), TALL * (1 - 0.1 * (1 - u)), TALL * (1 + 0.14 * (1 - u)), 6 * math.sin(math.pi * u), 0
		elseif t < STAY then -- one glad hop on the spot
			local u = (t - HOP) / LOOK
			local h = math.abs(math.sin(math.pi * u))
			return Vector2.new(from.X, from.Y - 0.05 * h), TALL * (1 + 0.07 * (1 - h)), TALL * (1 - 0.07 * (1 - h)), 9 * math.sin(2 * math.pi * u), 0
		end
		local p, s, e = dive(t, from, Vector2.new((from.X + at.X) / 2, math.min(from.Y, at.Y) - 0.2), at, tall) -- over a high arc
		return p, s, s, (if at.X < from.X then -1 else 1) * 34 * e, e
	end },
	{ Foot = 0.5, Extra = "cover_mid", Path = function(t, from, at, tall, extra, ratio) -- it sails in on a cloud, looks over the edge and jumps
		local u = math.min(1, t / STAY)
		local x = 1.25 + (from.X - 1.25) * (1 - (1 - u) ^ 2.2)
		local bob = 0.012 * math.sin(t * 7)
		if extra then -- the cloud: it dips as the pet jumps off, and sails on
			local gone = math.max(0, t - STAY)
			extra.Position = UDim2.fromScale(x - 0.9 * gone * gone, from.Y + 0.5 * TALL + bob + 0.05 * math.sin(math.min(1, gone / 0.3) * math.pi) - 0.35 * gone * gone)
			extra.Rotation, extra.ImageTransparency = 3 * math.sin(t * 4), math.clamp((gone - 0.25) / 0.25, 0, 1)
		end
		if t < STAY then
			local peek = math.clamp((t - 0.62) / 0.12, 0, 1) * (1 - math.clamp((t - 0.8) / 0.1, 0, 1)) -- down over the edge
			local crouch = math.clamp((t - 0.82) / 0.1, 0, 1)
			return Vector2.new(x - 0.02 * peek / ratio, from.Y + bob), TALL * (1 + 0.08 * crouch), TALL * (1 - 0.12 * crouch), 5 * math.sin(t * 5) * (1 - u) - 16 * peek, 0
		end
		local p, s, e = dive(t, from, Vector2.new(from.X + (at.X - from.X) * 0.3, math.min(from.Y, at.Y) - 0.32), at, tall)
		return p, s, s, -360 * smooth(e), e -- one somersault
	end },
	{ Foot = 0.8, Path = function(t, from, at, tall, _, ratio) -- a ball, along the foot of the screen; it shakes itself, then a low leap
		local roll = STAY - 0.26
		if t < roll then
			local u = t / roll
			local e = 1 - (1 - u) ^ 1.7
			local x = 1.2 + (from.X - 1.2) * e
			local hop = 0.2 * (1 - u) * math.abs(math.sin(math.pi * 2.5 * u + 0.6))
			return Vector2.new(x, from.Y - hop), TALL * 0.92, TALL * 0.92, -(1 - e) * (1.2 - from.X) * ratio / TALL * 115, 0
		elseif t < STAY then
			local u = (t - roll) / 0.26
			return from, TALL * (1 + 0.1 * math.sin(math.pi * u)), TALL * (1 - 0.08 * math.sin(math.pi * u)), 16 * math.sin(6 * math.pi * u) * (1 - u), 0
		end
		local p, s, e = dive(t, from, Vector2.new((from.X + at.X) / 2, (from.Y + at.Y) / 2 - 0.05), at, tall)
		return p, s * (1 + 0.18 * math.sin(math.pi * e)), s * (1 - 0.12 * math.sin(math.pi * e)), -20 * e, e -- stretched out
	end },
	{ Foot = 0.52, Stars = true, Path = function(t, from, at, tall, _, ratio) -- in flight from the right, once round, and straight in like a dart
		if t < STAY then
			local u = t / STAY
			local a = 2 * math.pi * smooth((u - 0.22) / 0.68)
			local x = 1.15 + (from.X - 1.15) * (1 - (1 - u) ^ 1.6)
			return Vector2.new(x - 0.17 * math.sin(a) / ratio, from.Y - 0.17 * (1 - math.cos(a))), TALL * 0.95, TALL * 0.95, -10 + math.deg(a), 0
		end
		local p, s, e = dive(t, from, from:Lerp(at, 0.55), at, tall)
		return p, s, s, 350 + (if at.X < from.X then -30 else 30) * math.min(1, e * 3), e
	end },
}

local function star(p, s, turn, color)
	local id = UITheme.image("vfx_star4")
	if not id then
		return
	end
	local st = Instance.new("ImageLabel")
	st.Name, st.Image, st.BackgroundTransparency, st.AnchorPoint, st.ZIndex = "Trail", id, 1, Vector2.new(0.5, 0.5), 3
	st.SizeConstraint, st.ImageColor3 = Enum.SizeConstraint.RelativeYY, color:Lerp(Color3.new(1, 1, 1), 0.4)
	st.Position, st.Size, st.Rotation = UDim2.fromScale(p.X, p.Y), UDim2.fromScale(s * 0.3, s * 0.3), turn
	st.Parent = gui
	TweenService:Create(st, TweenInfo.new(0.4), { ImageTransparency = 1, Size = UDim2.fromScale(s * 0.06, s * 0.06) }):Play()
	task.delay(0.42, function()
		st:Destroy()
	end)
end

local function fly(pet, i, n, way)
	local at, tall, cell, ratio = shot()
	if not at then
		return
	end
	local rar = rarity(pet.Rarity)
	if reduced() then
		glow(rar.Color)
		return
	end
	local f = UITheme.frame(gui, { Name = "Pet", Transparency = 1, ZIndex = 4 })
	f.SizeConstraint = Enum.SizeConstraint.RelativeYY
	local light = UITheme.glow(f, UDim2.fromScale(0.5, 0.52), UDim2.fromScale(1.5, 1.5), rar.Color, 0.7, 4)
	local vf = Instance.new("ViewportFrame")
	vf.Name, vf.BackgroundTransparency, vf.AnchorPoint, vf.ZIndex = "Picture", 1, Vector2.new(0.5, 0.5), 5
	vf.Position, vf.Size = UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1)
	vf.Ambient, vf.LightColor, vf.LightDirection = Color3.fromRGB(220, 220, 230), Color3.new(1, 1, 1), Vector3.new(-0.5, -1, -0.7) -- the Pets screen's (ScreenKit)
	vf.Parent = f
	Kit.petPicture(vf, pet.SpeciesId, pet.SizeTier, pet.MutMod, false, 1.05)
	local from = Vector2.new(0.5 + (i - (n + 1) / 2) * 0.2 / ratio * 1.4, way.Foot)
	local extra = nil
	local id = way.Extra and UITheme.image(way.Extra)
	if id then -- half of the picture: one heap
		extra = Instance.new("ImageLabel")
		extra.Name, extra.Image, extra.BackgroundTransparency, extra.AnchorPoint, extra.ZIndex = "Extra", id, 1, Vector2.new(0.5, 0.5), 6
		extra.ImageRectSize, extra.SizeConstraint, extra.Size = Vector2.new(512, 512), Enum.SizeConstraint.RelativeYY, UDim2.fromScale(TALL * 1.2, TALL * 1.2)
		extra.Parent = gui
	end
	local t0, trail = os.clock(), 0
	sfx("PetJoy", { Volume = 0.7, Pitch = 1 + 0.08 * (i - 1) })
	local dived = false
	while f.Parent do
		local t = os.clock() - t0
		if t >= LENGTH then
			break
		end
		if t >= STAY and not dived then
			dived = true
			sfx("WhooshBy", { Volume = 0.55, Pitch = 1.25 })
			local a2, t2 = shot()
			at, tall = a2 or at, t2 or tall
		end
		local p, wide, high, turn, e = way.Path(t, from, at, tall, extra, ratio)
		f.Position, f.Size, f.Rotation = UDim2.fromScale(p.X, p.Y), UDim2.fromScale(wide, high), turn
		if light then
			light.ImageTransparency = 0.3 + 0.4 * e
		end
		if (e > 0 or way.Stars) and t - trail > 0.045 then
			trail = t
			star(p, high, t * 400, rar.Color)
		end
		RunService.RenderStepped:Wait()
	end
	f:Destroy()
	if extra then
		extra:Destroy()
	end
	sfx("PickupChime", { Volume = 0.8, Pitch = 1 + 0.12 * (i - 1) })
	gulp(cell)
	burst(at, tall, rar.Color)
	glow(rar.Color)
end

local function work()
	if busy then
		return
	end
	busy = true
	task.spawn(function()
		while #queue > 0 do
			local calm = 0
			while calm < 0.3 do -- the HUD has stood for a moment
				local dt = task.wait(0.1)
				calm = if o.Ready() and shot() then calm + dt else 0
			end
			local list = queue
			queue = {}
			table.sort(list, function(a, b)
				return rarity(a.Rarity).Tier < rarity(b.Rarity).Tier
			end)
			while #list > MOST do
				table.remove(list, 1)
			end
			local left = #list
			turns += 1
			local way = WAYS[RunService:IsStudio() and tonumber(Players.LocalPlayer:GetAttribute("QABag")) or turns % #WAYS + 1]
			for i, pet in list do
				task.delay((i - 1) * APART, function()
					local ok, err = pcall(fly, pet, i, #list, way)
					if not ok then
						warn("[PetToBag] " .. tostring(err))
					end
					left -= 1
				end)
			end
			local t0 = os.clock()
			while left > 0 and os.clock() - t0 < 6 do
				task.wait(0.1)
			end
			task.wait(0.6) -- what flew out of the button is gone by then
			gui:ClearAllChildren()
		end
		busy = false
	end)
end

local function look()
	local owned = o.State.Profile.OwnedPets
	if type(owned) ~= "table" or Players.LocalPlayer:GetAttribute("DataLoaded") ~= true then
		return
	end
	local fresh, lost = {}, false
	if known then
		for uid in known do
			lost = lost or owned[uid] == nil
		end
		for uid, pet in owned do
			if not known[uid] and type(pet) == "table" then
				table.insert(fresh, pet)
			end
		end
	end
	local first = known == nil
	known = {}
	for uid in owned do
		known[uid] = true
	end
	if first or lost or #fresh == 0 then -- a merge takes pets and gives one: the Pets window shows that itself
		return
	end
	for _, pet in fresh do
		table.insert(queue, pet)
	end
	work()
end

function PetToBag.Busy() -- a pet flies, or waits for its turn
	return busy or #queue > 0
end

function PetToBag.Mount(playerGui, opts)
	o = opts
	gui = UITheme.screenGui(playerGui, "PetToBag", 14)
	o.State.Signals.ProfileChanged:Connect(look)
	local lp = Players.LocalPlayer
	lp:GetAttributeChangedSignal("DataLoaded"):Connect(look)
	look()
	local done = lp:GetAttribute("TutorialDone") == true
	lp:GetAttributeChangedSignal("TutorialDone"):Connect(function()
		if done or lp:GetAttribute("TutorialDone") ~= true then
			return
		end
		done = true
		task.spawn(function()
			for _ = 1, 600 do -- a minute at most
				if #queue == 0 and not busy and o.Ready() then
					glow(UITheme.Colors.Gold)
					return
				end
				task.wait(0.1)
			end
		end)
	end)
end

return PetToBag
