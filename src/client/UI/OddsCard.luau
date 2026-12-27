--!nocheck
-- OddsCard (2026-12-27): the list of the Winter Egg's chances, and the only ODDS button in the game: on the egg's own card (UI/EggCard).
-- Roblox asks for both where something rolled is sold for Robux (create.roblox.com/docs/production/monetization/paid-random-items): every
-- outcome with its true percent before the purchase, 100 together, and a word on the button. The numbers are EventsConfig.WinterEgg's, the
-- ones the server rolls with, printed as they are and never rounded.
--   Pill(parent, rect, z, onTap)   the blue word ODDS; the tap target is at least 48 x 44 px
--   Open(owner)                    the window, on a layer of its own; it goes when `owner` (a window's body) goes
--   Tile(parent, h, rect, o)       one of the six on its rarity's moving card, with its percent. h = a row of WinterEgg.Hatch, rect = x, y, w, h as
--                                  shares of the parent; o = { Px = { w, h }, Name = with its name and rarity too, Rise = it comes up into its place }.
--                                  Returns what clears its moving world. All six in full colour, the Secret too: who pays sees everything that can come out
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local TierScene = require(script.Parent:WaitForChild("TierScene"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))

local OddsCard = {}

local C = UITheme.Colors
local BLUE = Color3.fromHex("#2FA4FF")
local PAIR = { Color3.fromHex("#5B7DFF"), Color3.fromHex("#2A2F9E") }
local GOLD = Color3.fromRGB(252, 228, 84)
local CORNER = 0.1

local function calm()
	return UITheme.Motion ~= nil and UITheme.Motion.reduced == true
end

function OddsCard.Pill(parent, rect, z, onTap)
	local p = Kit.tsrPill(parent, { Name = "Odds", Color = BLUE, Text = "ODDS", Size = UDim2.fromScale(rect[3], rect[4]), Position = UDim2.fromScale(rect[1], rect[2]), ZIndex = z })
	local hit = Instance.new("TextButton")
	hit.Name, hit.Text, hit.AutoButtonColor, hit.BackgroundTransparency = "Hit", "", false, 1
	hit.AnchorPoint, hit.Position, hit.Size = Kit.CENTER, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1)
	hit.ZIndex = z + 5
	local least = Instance.new("UISizeConstraint")
	least.MinSize = Vector2.new(48, 44)
	least.Parent = hit
	hit.Parent = p
	hit.Activated:Connect(function()
		Kit.Sfx("UIClick")
		onTap()
	end)
	return p
end

-- a creature as large as its frame allows with nothing cut off: its face to the viewer, seen a little from below. It is fitted by its parts'
-- own boxes, which are tighter than the one box round all of it that Kit.petPicture goes by
local VIEW = CFrame.Angles(0, math.pi - 0.3, 0) * CFrame.Angles(math.rad(7), 0, 0)
local function portrait(vf, aspect)
	local cam, corners = vf.CurrentCamera, {}
	for _, p in vf:GetDescendants() do
		if p:IsA("BasePart") and p.Transparency < 1 then
			for i = 0, 7 do
				table.insert(corners, VIEW:PointToObjectSpace(p.CFrame * (p.Size / 2 * Vector3.new(if i % 2 == 0 then 1 else -1, if i // 2 % 2 == 0 then 1 else -1, if i // 4 == 0 then 1 else -1))))
			end
		end
	end
	local t = 0.96 * math.tan(math.rad(cam.FieldOfView / 2))
	local x, y, away = 0, 0, 40
	for _ = 1, 16 do -- each round puts it in the middle and moves the camera to where the longer side just fits
		local l, r, d, u = math.huge, -math.huge, math.huge, -math.huge
		for _, c in corners do
			local k = 1 / math.max(away - c.Z, 0.5)
			l, r, d, u = math.min(l, (c.X - x) * k), math.max(r, (c.X - x) * k), math.min(d, (c.Y - y) * k), math.max(u, (c.Y - y) * k)
		end
		x, y, away = x + (l + r) / 2 * away, y + (d + u) / 2 * away, away * math.max((r - l) / aspect, u - d) / (2 * t)
	end
	cam.CFrame = VIEW * CFrame.new(x, y, away)
end

function OddsCard.Tile(parent, h, rect, o)
	local def = PetsConfig.ById[h.Id]
	local t = UITheme.frame(parent, { Name = h.Id, Color = C.White, ZIndex = parent.ZIndex + 1 })
	Kit.place(t, table.unpack(rect))
	local z = t.ZIndex
	local face = Kit.tsrTile(t, def.Rarity, { Corner = CORNER, Bezel = 0.03, EdgeShare = 0.0034, Bare = true })
	local scene = TierScene.Mount(face.Face, def.Rarity, { Species = h.Id, Edge = face.Rim, Corner = CORNER, Focus = Vector2.new(0.5, 0.38), ZIndex = z + 2 })
	local veil = UITheme.frame(face.Face, { Name = "Veil", Color = face.Tone.Edge, ZIndex = z + 16 })
	UITheme.corner(veil, CORNER)
	local w, ht = o.Px[1], o.Px[2]
	local beside = o.Name and w > 1.5 * ht -- a phone's flat tile: the words to the right of the creature, not under it
	local from = if beside then 0.7 elseif o.Name then 0.46 else 0.6
	local g = Instance.new("UIGradient")
	g.Rotation = if beside then 0 else 90
	g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(if beside then 0.3 else from, 1), NumberSequenceKeypoint.new(from + 0.2, 0.42), NumberSequenceKeypoint.new(1, 0.16) })
	g.Parent = veil
	local wide, high = if beside then 0.48 else 0.97, if beside then 0.92 elseif o.Name then 0.6 else 0.86
	local vf = Kit.viewport(t, "Pet", { if beside then 0.26 else 0.5, 0.03 + high / 2, wide, high }, z + 20)
	if Kit.petPicture(vf, h.Id) then
		portrait(vf, wide * w / (high * ht))
		Kit.popOut(vf, { Shadow = 0.4 })
	end
	local function words(name, text, y, tall, color)
		Kit.place(UITheme.label(t, { Name = name, Text = text, Color = color or C.White, ZIndex = z + 24, Stroke = 0.13 }), if beside then 0.73 else 0.5, y, if beside then 0.48 else 0.92, tall)
	end
	if o.Name then
		words("PetName", def.Name, if beside then 0.24 else 0.69, if beside then 0.24 else 0.14)
		words("Rarity", string.upper(def.Rarity), if beside then 0.46 else 0.795, if beside then 0.18 else 0.095, Kit.rarityColor(def.Rarity):Lerp(C.White, 0.35))
	end
	words("Chance", EventsConfig.WinterEggPercent(h.Parts), if beside then 0.75 elseif o.Name then 0.905 else 0.875, if beside then 0.32 elseif o.Name then 0.14 else 0.21, GOLD)
	if o.Rise and not calm() then
		local home = t.Position
		t.Position = home + UDim2.fromScale(0, 0.1)
		TweenService:Create(t, TweenInfo.new(0.26, Enum.EasingStyle.Back), { Position = home }):Play()
	end
	return scene.Destroy
end

function OddsCard.Open(owner)
	local pg = Players.LocalPlayer:WaitForChild("PlayerGui")
	local old = pg:FindFirstChild("OddsUI")
	if old then
		old:Destroy()
	end
	local gui = UITheme.screenGui(pg, "OddsUI", 42) -- over the windows' own layer (40)
	local body = UITheme.frame(gui, { Name = "Body", Transparency = 1 })
	local W, H = gui.AbsoluteSize.X, gui.AbsoluteSize.Y
	local small = H < 480
	local h = if small then 0.95 * H else math.min(0.78 * H, 0.62 * W)
	local wide = math.min((if small then 0.97 else 0.9) * W, (if small then 1.95 else 1.45) * h)
	local box, close, dim = Kit.overlay(body, { Name = "OddsList", W = wide / W / 1.04, H = h / H / 1.04, TapOutside = true })
	local function rect(x, y, w, hh)
		return { (x + w / 2) / wide, (y + hh / 2) / h, w / wide, hh / h }
	end
	box.UIGradient.Color = Kit.slabSeq(PAIR)
	Kit.ownEdge(box, PAIR)
	local clears = {}
	local world = WindowScene.Mount(box, "Egg", 0.04)
	table.insert(clears, world and world.Destroy)

	local m = 0.026 * h
	local bar, line = math.max(0.1 * h, 44), math.max(0.062 * h, 18)
	Kit.text(box, { Name = "Title", Text = "WINTER EGG ODDS", XAlign = Enum.TextXAlignment.Left, Rect = rect(2 * m, m + 0.02 * bar, wide - bar - 5 * m, 0.96 * bar), Stroke = 0.13 }):SetAttribute("SculptGlow", true)
	Kit.button(box, { Name = "Close", Text = "X", Kind = "Red", TSR = true, Rect = rect(wide - m - bar, m, bar, bar), OnActivated = close })
	Kit.text(box, { Name = "Line", Text = "Every egg hatches one of these. Luck does not change these chances.", Rect = rect(2 * m, h - line - 0.8 * m, wide - 4 * m, line), Stroke = 0.12 })

	local top = 1.8 * m + bar
	local gw, gh, gap = wide - 2 * m, h - top - line - 1.6 * m, 0.8 * m
	local grid = UITheme.frame(box, { Name = "Grid", Transparency = 1, ZIndex = box.ZIndex + 3 })
	Kit.place(grid, table.unpack(rect(m, top, gw, gh)))
	local cw, ch = (gw - 2 * gap) / 3, (gh - gap) / 2
	task.spawn(function() -- one card a frame, one after the other
		for i, one in EventsConfig.WinterEgg.Hatch do
			if not dim.Parent then
				return
			end
			local col, row = (i - 1) % 3, (i - 1) // 3
			table.insert(clears, OddsCard.Tile(grid, one, { (col * (cw + gap) + cw / 2) / gw, (row * (ch + gap) + ch / 2) / gh, cw / gw, ch / gh }, { Px = { cw, ch }, Name = true, Rise = true }))
			task.wait()
		end
	end)

	local link = owner.Destroying:Connect(close)
	dim.Destroying:Connect(function()
		link:Disconnect()
		for _, clear in clears do
			clear()
		end
		task.defer(gui.Destroy, gui)
	end)
	if not calm() then
		local home = box.Position
		box.Position = home + UDim2.fromScale(0, 0.26)
		TweenService:Create(box, TweenInfo.new(0.3, Enum.EasingStyle.Back), { Position = home }):Play()
	end
	return close
end

return OddsCard
