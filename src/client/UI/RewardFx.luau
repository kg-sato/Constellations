--!nocheck
-- RewardFx: what the Daily Rewards and Playtime Gifts windows share: pictures by name, the pet a gift holds, a layer that cuts
-- at the window's rounded edge, and the claim burst.
-- Owner, 2026-12-21: "The glow escapes the whole UI". The cause: ClipsDescendants does not cut a picture that is turned
-- (every spinning ray is), so a halo or ray wider than its tile ran over the window's edge. A CanvasGroup cuts everything,
-- so in both windows every light, ray, shadow and flying piece lives in one (RewardFx.group), or is a disc no wider than
-- the tile it turns in.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local RewardFx = {}
local CENTER = Vector2.new(0.5, 0.5)
local WHITE = Color3.new(1, 1, 1)
local MAX = 110 -- flying pieces at once, however many gifts OPEN ALL opens

function RewardFx.reduced()
	return UITheme.Motion ~= nil and UITheme.Motion.reduced == true
end

-- an uploaded picture; rect = { x, y, w, h }, centre and size in shares of parent. nil while the name has no id
function RewardFx.picture(parent, name, image, rect, z, tint, alpha)
	local id = UITheme.image(image)
	if not id then
		return nil
	end
	local l = Instance.new("ImageLabel")
	l.Name, l.Image, l.BackgroundTransparency, l.AnchorPoint, l.ZIndex = name, id, 1, CENTER, z
	l.Position, l.Size = UDim2.fromScale(rect[1], rect[2]), UDim2.fromScale(rect[3], rect[4])
	l.ImageColor3, l.ImageTransparency = tint or WHITE, 1 - (alpha or 1)
	l.Parent = parent
	return l
end

-- Day 25 (TSR-02: shop pets stand on the card art and break out of it): a pet's picture with a thick dark outline and
-- Kit.popOut's soft shadow, in a holder free to run past its card's edges. rect = { x, y, w, h } on parent. how: "turn" = it
-- moves for a few seconds in turn, as in the Pets and Index grids; "live" = all the time. stand = its feet are on the
-- rect's foot, else it is in the middle.
function RewardFx.pet(parent, speciesId, mut, rect, z, how, stand)
	local holder = Kit.box(parent, "Pet", rect, z)
	local size = if how == "live" then 0.8 else 0.88 -- a live one hops
	local vf = Kit.viewport(holder, "View", { 0.5, 0.5, size, size }, z + 2)
	Kit.popOut(vf, { Shadow = 0.55, Grow = 0.04 }) -- TSR's thick dark rim
	if how == "live" then
		Kit.petAlive(vf, speciesId, "Normal", mut)
	elseif Kit.petPicture(vf, speciesId, "Normal", mut, false, nil, if stand then 0.96 else nil) then
		-- far enough for the whole pet from any side, so nothing is cut while it moves (the live preview's distance)
		local cam, px = vf.CurrentCamera, vf.AbsoluteSize
		if cam then -- (none: it is a picture)
			local box, size = vf:FindFirstChildWhichIsA("Model"):GetBoundingBox()
			local r, t = math.max(size.X, size.Z) * 0.575, math.tan(math.rad(cam.FieldOfView / 2))
			local aspect = math.clamp(px.X / math.max(px.Y, 1), 0.4, 2.5)
			local far = (math.max(r / (t * aspect), size.Y / 2 / t) + r) * 1.05
			local up = if stand then 0.92 * far * t - 0.5 * size.Y - 0.2 * r else 0
			cam.CFrame = CFrame.new(box.Position) * cam.CFrame.Rotation * CFrame.new(0, up, far)
		end
		if how == "turn" then
			Kit.PV().RegisterTile(vf)
		end
	end
	return holder
end

-- a 2x Money gift pays money to an owner of the 2x Money pass (HubServer)
function RewardFx.passOwner()
	return string.find("," .. (Kit.Attr("PassesOwned") or "") .. ",", ",DoubleStardust,", 1, true) ~= nil
end

-- ... that saves all three pets of every landing: he gets 2x Luck where others get Save All 3 (EventsConfig.GiftFor)
function RewardFx.alwaysSaves()
	return string.find("," .. (Kit.Attr("PassesOwned") or "") .. ",", ",MultiPet,", 1, true) ~= nil
end

-- the light on what a gift shows: a pet (its picture View) or Save All 3 (its cards)
function RewardFx.tint(view, color)
	for _, d in view:GetDescendants() do
		if d.Name == "Image" and d:IsA("ImageLabel") or d.Name == "View" and d.Parent == view then
			d.ImageColor3 = color
		end
	end
end

-- Save All 3 as a gift (owner, 2026-12-30: "hard to understand from just text"; three paws and "x3" until then): the three pets of a rescue
-- as cards, each with a green tick, and its name under them
-- small = a phone's tile: the words over the picture's foot, as large as the tile is wide
function RewardFx.saveAll(parent, rect, z, small)
	local box = Kit.box(parent, "SaveAll", rect, z)
	UITheme.icon(box, "icon_save3", { Name = "Pic", Size = UDim2.fromScale(1.12, 1.12), Position = UDim2.fromScale(0.5, 0.42), ZIndex = z })
	Kit.text(box, { Name = "What", Text = "SAVE ALL 3!", Rect = if small then { 0.5, 0.56, 1.04, 0.56 } else { 0.5, 0.95, 0.96, 0.24 }, ZIndex = z + 4, Stroke = 0.16 })
	return box
end

-- a wide painting stored as image_l and image_r (tools/art/ui_rewards_art.py, halves: 800 of 1584 columns each)
function RewardFx.halves(parent, name, image, rect, z)
	local w = rect[3] * 800 / 1584
	local off = (rect[3] - w) / 2
	RewardFx.picture(parent, name .. "L", image .. "_l", { rect[1] - off, rect[2], w, rect[4] }, z)
	RewardFx.picture(parent, name .. "R", image .. "_r", { rect[1] + off, rect[2], w, rect[4] }, z)
end

-- feathers that sway slowly through a scene (still under Reduced Motion). ratio = the scene's height / width; each one is
-- { x, y, height, seconds, ZIndex }, in shares of the scene
function RewardFx.feathers(parent, ratio, list)
	for i, f in list do
		local feather = RewardFx.picture(parent, "Feather" .. i, "vfx_feather", { f[1], f[2], f[3] * ratio, f[3] }, f[5], nil, 0.85)
		if feather then
			feather.Rotation = -30
			Kit.loop(feather, f[4], { Position = UDim2.fromScale(f[1] + 0.035, f[2] + 0.09), Rotation = 25 }, i)
		end
	end
end

-- a layer over the whole of parent that cuts everything in it at the rounded corner
function RewardFx.group(parent, name, corner, z)
	local g = Instance.new("CanvasGroup")
	g.Name = name
	g.AnchorPoint, g.Position, g.Size = CENTER, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1)
	g.BackgroundTransparency, g.ZIndex = 1, z
	UITheme.corner(g, corner)
	g.Parent = parent
	return g
end

-- a painting covers its frame's own edge: the dark line outside and the light line inside, drawn again over it
function RewardFx.edge(parent, corner, z, o)
	local f = UITheme.frame(parent, { Name = "Edge", Transparency = 1, ZIndex = z })
	UITheme.corner(f, corner)
	UITheme.outline(f, o)
	return f
end

-- one endless turn after the other (nil and still under Reduced Motion)
function RewardFx.spin(gui, seconds)
	if not gui or RewardFx.reduced() then
		return nil
	end
	local tw = TweenService:Create(gui, TweenInfo.new(seconds, Enum.EasingStyle.Linear, Enum.EasingDirection.In, -1), { Rotation = gui.Rotation + 360 })
	tw:Play()
	gui.Destroying:Connect(function()
		tw:Cancel()
	end)
	return tw
end

-- a hop, once: a squash, the jump, the landing, with its foot where it was. rest = { x, y, w, h }, its place at rest; by =
-- how high, in its own heights
function RewardFx.hop(gui, rest, by)
	local x, y, w, h = rest[1], rest[2], rest[3], rest[4]
	local from = 0
	for _, s in { { 0.1, 0, 1.07, 0.9 }, { 0.2, by, 0.96, 1.05 }, { 0.17, 0, 1.08, 0.9 }, { 0.3, 0, 1, 1 } } do
		local style = if from == 0 or s[2] > 0 then Enum.EasingStyle.Quad elseif s[4] < 1 then Enum.EasingStyle.Quad else Enum.EasingStyle.Back
		local way = if from > 0 and s[2] == 0 and s[4] < 1 then Enum.EasingDirection.In else Enum.EasingDirection.Out
		task.delay(from, function()
			if gui.Parent then
				TweenService:Create(gui, TweenInfo.new(s[1], style, way), { Position = UDim2.fromScale(x, y + h * ((1 - s[4]) / 2 - s[2])), Size = UDim2.fromScale(w * s[3], h * s[4]) }):Play()
			end
		end)
		from += s[1]
	end
end

-- a white sheet over a piece, inside its own corner, that fades: the hit of a claim
function RewardFx.flash(piece, corner, z)
	if RewardFx.reduced() then
		return
	end
	local f = UITheme.frame(piece, { Name = "Flash", Color = WHITE, Transparency = 0.1, ZIndex = z })
	UITheme.corner(f, corner)
	TweenService:Create(f, TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 1 }):Play()
	task.delay(0.45, function()
		f:Destroy()
	end)
end

-- The claim burst: a gold sun opens behind the claim, a white flash dies in it, and what was won flies out in a fountain,
-- turning over as it falls. RewardFx.layer(parent, corner, z) -> burst(o); o: X, Y (shares of parent), Size (px, the
-- sun's width), Bits (picture names; "vfx_feather" and "vfx_star4" take o.Color), N (16).
-- One layer and one clock per window; both rest while nothing flies.
function RewardFx.layer(parent, corner, z)
	local group = RewardFx.group(parent, "Burst", corner, z)
	group.Visible = false
	local live, free, conn = {}, {}, nil
	local rng = Random.new()
	local W, H = 1, 1

	local function piece(image, tint)
		local id = UITheme.image(image)
		if not id or #live >= MAX then
			return nil
		end
		local p = table.remove(free)
		if not p then
			local l = Instance.new("ImageLabel")
			l.Name, l.BackgroundTransparency, l.AnchorPoint = "Bit", 1, CENTER
			l.Parent = group
			p = { Gui = l }
		end
		p.Gui.Image, p.Gui.ImageColor3, p.Gui.Visible = id, tint or WHITE, true
		p.T, p.Tumble = 0, nil
		table.insert(live, p)
		return p
	end

	local function step(dt)
		dt = math.min(dt, 0.05)
		for i = #live, 1, -1 do
			local p = live[i]
			local g = p.Gui
			p.T += dt
			local q = p.T / p.Life
			if q < 0 then
				g.Visible = false -- not thrown yet
			elseif q >= 1 then
				g.Visible = false
				live[i] = live[#live]
				live[#live] = nil
				table.insert(free, p)
			elseif p.Grow then -- the sun and the flash: they open fast and fade
				local open = 1 - (1 - math.min(1, q / 0.45)) ^ 3
				local s = p.S * (p.Grow + (1 - p.Grow) * open)
				g.Size = UDim2.fromScale(s / W, s / H)
				g.Rotation += p.Spin * dt
				g.ImageTransparency = if q < 0.35 then 0 else (q - 0.35) / 0.65
			else
				local drag = math.exp(-2.2 * dt)
				p.VX *= drag
				p.VY = p.VY * drag + p.G * dt
				p.X += p.VX * dt
				p.Y += p.VY * dt
				local face = if p.Tumble then 0.25 + 0.75 * math.abs(math.cos(p.T * p.Tumble)) else 1
				local s = p.S * math.min(1, p.T / 0.1)
				g.Visible = true
				g.Size = UDim2.fromScale(s * face / W, s / H)
				g.Position = UDim2.fromScale(p.X / W, p.Y / H)
				g.Rotation += p.Spin * dt
				g.ImageTransparency = if q < 0.7 then 0 else (q - 0.7) / 0.3
			end
		end
		if #live == 0 then
			conn:Disconnect()
			conn = nil
			group.Visible = false
		end
	end
	group.Destroying:Connect(function()
		if conn then
			conn:Disconnect()
			conn = nil
		end
	end)

	return function(o)
		W, H = math.max(1, group.AbsoluteSize.X), math.max(1, group.AbsoluteSize.Y)
		if RewardFx.reduced() or not group.Parent then
			return
		end
		local x, y, size = o.X * W, o.Y * H, o.Size
		for i, s in { { "rew_burst", 1, 0.95, 0.3, 90 }, { "vfx_glow", 1.1, 0.4, 0.5, 0 } } do
			local p = piece(s[1])
			if p then
				p.S, p.Life, p.Grow, p.Spin = size * s[2], s[3], s[4], s[5]
				p.Gui.ZIndex, p.Gui.Position, p.Gui.Rotation = i, UDim2.fromScale(x / W, y / H), rng:NextInteger(0, 359)
			end
		end
		local n = o.N or 16
		for i = 1, n do
			local bit = o.Bits[(i - 1) % #o.Bits + 1]
			local soft = string.sub(bit, 1, 4) == "vfx_"
			local p = piece(bit, if soft then o.Color or WHITE else WHITE)
			if not p then
				break
			end
			-- a fountain: it pours up out of the claim in a fan for a fifth of a second, the straight ones highest
			local a = rng:NextNumber(-1, 1)
			local v = size * rng:NextNumber(1.5, 3.1) * (1 - 0.35 * a * a)
			p.T = -0.2 * (i - 1) / n
			p.X, p.Y = x + a * size * 0.12, y + size * 0.04
			p.VX, p.VY = math.sin(a * 1.15) * v * 0.9, -math.cos(a * 1.15) * v
			p.G = size * (if bit == "vfx_feather" then 1.6 else 4)
			p.S = size * (if soft then rng:NextNumber(0.13, 0.2) else rng:NextNumber(0.13, 0.19))
			p.Life = rng:NextNumber(0.9, 1.35)
			p.Spin = rng:NextNumber(90, 260) * (if i % 2 == 0 then 1 else -1)
			p.Tumble = if bit == "rew_bill" or bit == "rew_coin" then rng:NextNumber(6, 11) else nil
			p.Grow = nil
			p.Gui.ZIndex, p.Gui.Rotation = 3 + i % 3, rng:NextInteger(0, 359)
		end
		group.Visible = true
		if not conn then
			conn = RunService.RenderStepped:Connect(UITheme.wrap("RewardFx", step))
		end
		step(0)
	end
end

-- the pictures of both windows are fetched once the first screen has settled (asked with a label: an id alone answers Failure)
-- and stay in memory, a label each, a dot that is all but clear: else they come 0.3 s after their window
task.delay(12, function()
	local keep = Instance.new("ScreenGui")
	keep.Name, keep.ResetOnSpawn = "RewardKeep", false
	keep.Parent = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
	for name in UITheme.AssetIds do
		if string.find(name, "^rew_") or string.find(name, "^icon_cash") or name == "icon_timer" or name == "icon_streak" or name == "icon_lock" then
			local im = Instance.new("ImageLabel")
			im.Image = UITheme.image(name) or ""
			pcall(function()
				game:GetService("ContentProvider"):PreloadAsync({ im })
			end)
			im.AnchorPoint, im.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.001, 0.001)
			im.Size, im.ImageTransparency, im.BackgroundTransparency, im.Parent = UDim2.fromScale(0.002, 0.002), 0.98, 1, keep
		end
	end
end)

return RewardFx
