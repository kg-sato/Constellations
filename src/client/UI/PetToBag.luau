--!nocheck
-- PetToBag (owner, 2026-12-22: "After the tutorial / after every round, there should be soemthing that highlights / drifts to
-- the pets ... a visual queue of the pet going into your bag / pets menu"): a pet that joined the save (a rescue, a gift, a
-- daily) hops up from the foot of the screen as soon as the hub HUD stands, looks about and dives into the Pets button. The
-- button gulps it and glows until a window is opened. When the tutorial ends the button glows too.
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
local TALL = 0.27 -- a pet's picture, share of the screen's height
local GLOW_SECONDS = 14

local gui, o = nil, nil
local known = nil -- the uids already seen; nil until the save is here
local queue = {}
local busy = false
local glowToken = 0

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

local function fly(pet, i, n)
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
	vf.Ambient, vf.LightColor, vf.LightDirection = Color3.fromRGB(190, 190, 205), Color3.fromRGB(255, 250, 240), Vector3.new(-0.5, -1, -0.6)
	vf.Parent = f
	Kit.petPicture(vf, pet.SpeciesId, pet.SizeTier, pet.MutMod, false, 1.05)
	local from = Vector2.new(0.5 + (i - (n + 1) / 2) * 0.2 / ratio * 1.4, 0.6)
	local up = Vector2.new((from.X + at.X) / 2, math.min(from.Y, at.Y) - 0.2)
	local t0, trail = os.clock(), 0
	sfx("PetJoy", { Volume = 0.7, Pitch = 1 + 0.08 * (i - 1) })
	local dived = false
	while f.Parent do
		local t = os.clock() - t0
		if t < HOP then -- a jump out of the screen's foot, a little past its place and back
			local u = t / HOP
			local y = 1.2 + (from.Y - 1.2) * (1 - (1 - u) ^ 3) - 0.06 * math.sin(math.pi * u)
			f.Position, f.Rotation = UDim2.fromScale(from.X, y), 6 * math.sin(math.pi * u)
			f.Size = UDim2.fromScale(TALL * (1 - 0.1 * (1 - u)), TALL * (1 + 0.14 * (1 - u)))
		elseif t < HOP + LOOK then -- one glad hop on the spot
			local u = (t - HOP) / LOOK
			local h = math.abs(math.sin(math.pi * u))
			f.Position, f.Rotation = UDim2.fromScale(from.X, from.Y - 0.05 * h), 9 * math.sin(2 * math.pi * u)
			f.Size = UDim2.fromScale(TALL * (1 + 0.07 * (1 - h)), TALL * (1 - 0.07 * (1 - h)))
		elseif t < HOP + LOOK + DIVE then -- over a high arc into the button
			if not dived then
				dived = true
				sfx("WhooshBy", { Volume = 0.55, Pitch = 1.25 })
				local a2, t2 = shot()
				at, tall = a2 or at, t2 or tall
			end
			local u = (t - HOP - LOOK) / DIVE
			local e = u * u * (2.2 - 1.2 * u)
			local p = from:Lerp(up, e):Lerp(up:Lerp(at, e), e)
			local s = TALL + (tall * 0.62 - TALL) * smooth(e)
			f.Position, f.Size, f.Rotation = UDim2.fromScale(p.X, p.Y), UDim2.fromScale(s, s), (if at.X < from.X then -1 else 1) * 34 * e
			if light then
				light.ImageTransparency = 0.3 + 0.4 * e
			end
			if t - trail > 0.045 then
				trail = t
				local id = UITheme.image("vfx_star4")
				if id then
					local st = Instance.new("ImageLabel")
					st.Name, st.Image, st.BackgroundTransparency, st.AnchorPoint, st.ZIndex = "Trail", id, 1, Vector2.new(0.5, 0.5), 3
					st.SizeConstraint, st.ImageColor3 = Enum.SizeConstraint.RelativeYY, rar.Color:Lerp(Color3.new(1, 1, 1), 0.4)
					st.Position, st.Size, st.Rotation = UDim2.fromScale(p.X, p.Y), UDim2.fromScale(s * 0.3, s * 0.3), t * 400
					st.Parent = gui
					TweenService:Create(st, TweenInfo.new(0.4), { ImageTransparency = 1, Size = UDim2.fromScale(s * 0.06, s * 0.06) }):Play()
					task.delay(0.42, function()
						st:Destroy()
					end)
				end
			end
		else
			break
		end
		RunService.RenderStepped:Wait()
	end
	f:Destroy()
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
			for i, pet in list do
				task.delay((i - 1) * APART, function()
					local ok, err = pcall(fly, pet, i, #list)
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
