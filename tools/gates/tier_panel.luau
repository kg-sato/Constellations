-- tools/tier_shots.py runs this in the playing client: a test panel for the pet-tier worlds (TierScene), built the way
-- PetsScreen builds a tile and a stat card. MODE: sheet (the 13 tiers side by side), still (the sheet under Reduced Motion),
-- load (40 small tiles, for the cost),
-- cards:Rarity,Rarity (stat cards at their real size), off
local MODE = "%MODE%"
local p = game:GetService("Players").LocalPlayer
local UI = p.PlayerScripts.UI
local UITheme = require(game:GetService("ReplicatedStorage").Shared.UI.UITheme)
local PetsConfig = require(game:GetService("ReplicatedStorage").Config.PetsConfig)
local Kit, TierScene = require(UI.ScreenKit), require(UI.TierScene)
local PV = require(p.PlayerScripts.PetVisualController)
Kit.Setup({ Get = function(n) -- this code has its own copy of every module, so the Kit is told where pets come from
	return if n == "PetVisualController" then PV else nil
end })
local old = p.PlayerGui:FindFirstChild("QATiers")
if old then
	old:Destroy()
end
if MODE == "off" then
	return "PANEL off"
end
-- a pet for each tier; no species is Eternal, Cosmic or Supreme yet, so three others stand in
local PETS = { Common = "SkyChick", Uncommon = "WindBunny", Rare = "CloudPuppy", Epic = "GalaxyShark", Legendary = "CosmicLion", Mythic = "StormDragon",
	Sacred = "PolarisBear", Divine = "ZeusEagle", Celestial = "AriesRam", Eternal = "SpiralNautilus", Cosmic = "NebulaDragon", Supreme = "SpectrumGlider", Secret = "VoidKitsune" }
UITheme.Motion = UITheme.Motion or {}
UITheme.Motion.reduced = MODE == "still" -- this code's own copy, not the game's
local gui = Instance.new("ScreenGui")
gui.Name, gui.IgnoreGuiInset, gui.DisplayOrder, gui.ZIndexBehavior = "QATiers", true, 900, Enum.ZIndexBehavior.Sibling
local back = UITheme.frame(gui, { Name = "Back", Color = Color3.fromRGB(84, 46, 160), Size = UDim2.fromScale(1, 1) })
gui.Parent = p.PlayerGui
if MODE ~= "load" and MODE ~= "still" then -- the tiles and cards stand before the Pets window's painting, as in the game
	pcall(function()
		require(UI.WindowScene).Mount(back, "Pets", 0)
	end)
end
local V = gui.AbsoluteSize
local RunService = game:GetService("RunService")
-- the pictures are still ones here; a slow look round shows that they stand in front of a world, not on it
local function alive(view, k)
	local cam, at = view.CurrentCamera, view:FindFirstChildOfClass("Model")
	if not (cam and at) or MODE == "load" or MODE == "still" then
		return
	end
	local mid, base = at:GetBoundingBox().Position, cam.CFrame
	local c
	c = RunService.RenderStepped:Connect(function()
		if not view.Parent then
			c:Disconnect()
			return
		end
		local t = os.clock() + k
		cam.CFrame = CFrame.new(mid) * CFrame.Angles(0, 0.24 * math.sin(t * 0.9), 0) * CFrame.new(-mid) * base * CFrame.new(0, 0.05 * math.sin(t * 2.6), 0)
	end)
end

local function tile(rarity, x, y, px, named)
	local species = PETS[rarity]
	local cell = UITheme.frame(back, { Name = rarity, Transparency = 1, Size = UDim2.fromScale(px / V.X, px / V.Y), Position = UDim2.fromScale(x / V.X, y / V.Y), ZIndex = 2 })
	local b = UITheme.frame(cell, { Name = "Tile", Size = UDim2.fromScale(0.92, 0.92), ZIndex = 3 })
	b.ClipsDescendants = true
	local tt = Kit.tsrTile(b, rarity, { Corner = 0.16 })
	tt.Rays.Visible, tt.Glow.Visible = false, false
	local inner = UITheme.frame(cell, { Name = "Inner", Transparency = 1, Size = b.Size, ZIndex = 4 })
	local pop = TierScene.Pop(rarity)
	local view = Kit.viewport(inner, "View", { 0.5, 0.45, pop, 1.1 * pop }, 6)
	Kit.popOut(view, { Grow = 0.03, Shadow = 0.35 })
	TierScene.Mount(tt.Face, rarity, { Species = species, Front = inner, FrontZIndex = 7, Edge = tt.Rim, Corner = tt.Face:FindFirstChildOfClass("UICorner").CornerRadius.Scale })
	local cash = Kit.text(inner, { Name = "Mult", Text = "$1.3M/s", Rect = { 0.5, 0.85, 0.94, 0.22 }, ZIndex = 9, Stroke = 0.18 })
	Kit.textStyle(cash, "Cash")
	if named then
		local n = Kit.text(back, { Name = rarity .. "Name", Text = rarity, Rect = { x / V.X, (y + px * 0.55) / V.Y, px / V.X, px * 0.13 / V.Y }, ZIndex = 5, Stroke = 0.14 })
		Kit.textStyle(n, "Name")
	end
	Kit.petPicture(view, species, "Normal", "None", false)
	alive(view, x)
end

local order = PetsConfig.RarityOrder
if MODE == "sheet" or MODE == "still" then
	local cols = if V.X / V.Y > 1.4 then 5 else 4
	local rows = math.ceil(#order / cols)
	local px = math.min(V.X / (cols * 1.12 + 0.2), V.Y / (rows * 1.22 + 0.1))
	for i, r in order do
		local row = (i - 1) // cols
		local n = math.min(cols, #order - row * cols)
		tile(r, V.X / 2 + ((i - 1) % cols - (n - 1) / 2) * px * 1.12, V.Y / 2 + (row - (rows - 1) / 2) * px * 1.2 - px * 0.05, px, true)
	end
elseif MODE == "load" then
	local px = math.min(V.X / 10.4, V.Y / 4.4)
	for i = 0, 39 do
		tile(order[i % 13 + 1], V.X / 2 + (i % 10 - 4.5) * px * 1.03, V.Y / 2 + (i // 10 - 1.5) * px * 1.05, px, false)
	end
else
	local list = string.split(string.split(MODE, ":")[2], ",")
	local h = math.min(V.Y * 0.8, V.X / #list * 0.92 / 0.62)
	for i, r in list do
		local box = UITheme.frame(back, { Name = "Side" .. i, Transparency = 1, Size = UDim2.fromScale(h * 0.64 / V.X, h / V.Y), Position = UDim2.fromScale((i - 0.5) / #list, 0.5), ZIndex = 3 })
		local card = Kit.card3D(box, { Name = "StatCard", Idle = false })
		local tone = Kit.tsrTone(r)
		card.Paint(tone.Card, tone.Edge)
		card.Fill.Parent.Shade.Visible = false -- the world has its own light
		local pop = TierScene.Pop(r)
		local vf = Kit.viewport(card.Face, "View", { 0.5, 0.31, 0.92 * pop, 0.46 * pop }, 3)
		Kit.popOut(vf, { Grow = 0.025 })
		TierScene.Mount(card.Fill, r, { Species = PETS[r], Group = true, Corner = 0.05, Focus = Vector2.new(0.5, 0.31), Front = card.Face, FrontZIndex = 4 })
		local n = Kit.text(card.Face, { Name = "PetName", Text = PetsConfig.Get(PETS[r]).Name, Rect = { 0.5, 0.055, 0.9, 0.07 }, ZIndex = 6, Stroke = 0.14 })
		Kit.textStyle(n, "Name")
		Kit.petPicture(vf, PETS[r], "Normal", "None", false, 0.86)
		alive(vf, i)
	end
end
return "PANEL " .. MODE .. " " .. tostring(V)
