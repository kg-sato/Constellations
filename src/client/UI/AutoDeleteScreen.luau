--!nocheck
-- AutoDeleteScreen (S5, Wave 2; REF-181): rarity checkbox grid: every rarity a section he has reached can delete; each section
-- still keeps its two rarest (PetsConfig.RareTier). A red trash box = that rarity is auto-deleted on every roll. Tap -> HubAction ToggleAutoDelete
-- { Rarity, On } (optimistic, reconciled by the AutoDeleteRarities snapshot). Locked until AutoDeleteUnlocked
-- (Thunder Spire breakthrough). DONE returns to the Pets screen.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local TierScene = require(script.Parent:WaitForChild("TierScene"))

local AutoDeleteScreen = {}

local C = UITheme.Colors

function AutoDeleteScreen.Build(body, _args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local bh = Kit.tap(d, 0.2)
	Kit.text(body, { Name = "Head", Text = "Red pets are deleted for you", Color = C.Gold, Rect = { 0.5, 0.07, 0.8, 0.1 } })
	local pending = {} -- rarity -> wanted state until the snapshot confirms
	local cells = {}
	local refresh -- assigned below (buttons call it)
	local RARITIES = {}
	for _, r in PetsConfig.RarityOrder do
		if PetsConfig.Rarities[r].Tier < PetsConfig.RareTier(math.max(3, Kit.Num("BestZone", 1))) then
			table.insert(RARITIES, r)
		end
	end
	local COLS = if #RARITIES > 9 then 4 else 3
	local cw = 0.96 / COLS
	local rows = math.ceil(#RARITIES / COLS)
	local gap = 0.025
	local rh = math.min(bh, (1 - bh - 0.03 - 0.13 - (rows - 1) * gap) / rows) -- the grid ends above the DONE row
	for i, r in RARITIES do
		local col, row = (i - 1) % COLS, (i - 1) // COLS
		local y = 0.13 + rh / 2 + row * (rh + gap)
		local b = Kit.button(body, {
			Name = r,
			Text = string.upper(r),
			Kind = "Slate",
			Rect = { 0.02 + (col + 0.5) * cw, y, cw - 0.02, rh },
			OnActivated = function()
				local cur = cells[r].On
				pending[r] = not cur
				Kit.HubAction("ToggleAutoDelete", { Rarity = r, On = not cur })
				refresh()
			end,
		})
		local c = PetsConfig.Rarities[r].Color
		-- a locked tile is half clear: the dark ground under it keeps its name readable over the window's moving sky
		local ground = UITheme.frame(b.Parent, { Name = "Ground", Color = UITheme.shade(c, -0.75), Transparency = 0.3, ZIndex = b.ZIndex - 1 })
		UITheme.corner(ground, 0.26)
		local g = b:FindFirstChildOfClass("UIGradient")
		if g then
			g.Color = ColorSequence.new(UITheme.shade(c, 0.2), UITheme.shade(c, -0.3))
		end
		-- 2026-12-22 (owner: "Not just feathers but the idea / concept of having a fun background"): the rarity's own moving
		-- world, as on its pets' tiles
		local art = Kit.artLayer(b, 0.26)
		TierScene.Mount(art, r, { Focus = Vector2.new(0.5, 0.5), Level = 2 })
		local label = b:FindFirstChild("Label")
		local aspect = (cw - 0.02) * d.A / rh
		local boxW = 0.7 / aspect
		local lw = 1 - boxW - 0.16 -- a gap after the box: the label's stroke touched it on phones
		if label then
			label.Size = UDim2.fromScale(lw, 0.62)
			label.Position = UDim2.fromScale(boxW + 0.11 + lw / 2, 0.42)
		end
		local first = nil -- its commonest pet: a rarity's odds are those of the section
		for _, def in PetsConfig.List do
			first = first or (if def.Rarity == r then def else nil)
		end
		Kit.text(b, { Name = "Chance", Text = "1 in " .. LuckMath.CardOneIn(LuckMath.ShownOneIn(1, { SpeciesId = first.Id })), Rect = { boxW + 0.11 + lw / 2, 0.8, lw, 0.26 }, ZIndex = b.ZIndex + 3, Stroke = 0.12 })
		local box = UITheme.frame(b, { Name = "Box", Color = C.White, Size = UDim2.fromScale(boxW, 0.7), Position = UDim2.fromScale(0.06 + boxW / 2, 0.5), ZIndex = b.ZIndex + 3 })
		UITheme.corner(box, 0.22)
		UITheme.stroke(box, 0.08, nil, Enum.ApplyStrokeMode.Border)
		local trash = UITheme.icon(box, "icon_trash", { Name = "Trash", Size = UDim2.fromScale(0.86, 0.86), ZIndex = box.ZIndex + 1 })
		cells[r] = { Button = b, Box = box, Trash = trash, Art = art, On = false }
	end
	-- the note shares the bottom row with DONE (left of it): under the grid it fell on DONE when phone buttons grew
	local ny = 1 - bh / 2 - 0.01
	Kit.text(body, { Name = "Note", Text = "Each section always keeps its rarest pets.", Rect = { 0.33, ny, 0.62, math.min(bh, 0.16) }, Stroke = 0.1 })
	local lockNote = Kit.text(body, { Name = "Locked", Text = "Reach THUNDER SPIRE to unlock Auto-Delete!", Color = C.Gold, Rect = { 0.33, ny, 0.62, math.min(bh, 0.16) } })
	Kit.button(body, { Name = "Done", Text = "DONE", Kind = "Lime", Rect = { 0.82, ny, 0.3, bh }, OnActivated = function()
		Kit.Open("Pets")
	end })

	refresh = function()
		local p = Kit.Profile()
		local unlocked = p.AutoDeleteUnlocked == true
		local set = if type(p.AutoDeleteRarities) == "table" then p.AutoDeleteRarities else {}
		for r, c in cells do
			local server = set[r] == true
			if pending[r] ~= nil and pending[r] == server then
				pending[r] = nil
			end
			local on = if pending[r] ~= nil then pending[r] else server
			c.On = on
			c.Box.BackgroundColor3 = if on then Color3.fromRGB(235, 45, 45) else C.White
			c.Trash.Visible = on
			Kit.setButton(c.Button, nil, nil, not unlocked)
			c.Art.GroupTransparency = if unlocked then 0 else 0.7
		end
		lockNote.Visible = not unlocked
		local note = body:FindFirstChild("Note")
		if note then
			note.Visible = unlocked
		end
	end
	-- a failed toggle (server refused) drops the optimistic state
	local st = Kit.State()
	if st then
		bag.add(st.Signals.HubActionResult:Connect(function(action, ok)
			if action == "ToggleAutoDelete" and not ok then
				table.clear(pending)
				refresh()
			end
		end))
	end
	Kit.watch(bag, { "AutoDeleteRarities", "AutoDeleteUnlocked" }, nil, refresh)
	refresh()
	return bag.clear
end

return AutoDeleteScreen
