--!nocheck
-- WingShopScreen (S5, Wave 2; REF-184, master prompt 4.3 "Deterministic Wing / Upgrade Shop"): horizontal scrolling
-- row of tall pastel cards (3 visible, 6 total). Each card: bold title + speed / stamina subtitle + Wing Power
-- multiplier, rotating ViewportFrame (PetVisualController.CreateWingPreview), plum "Tier N" pill with green text and a
-- full-width bottom button: EQUIPPED (slate), EQUIP (lime, HubAction EquipWing), amber stardust cost for the next
-- tier (HubAction BuyWing), "NEED 1.2K MORE" (slate, disabled) when short, locked cost for later tiers. The equipped
-- card gets the neon-lime border. Results are toasted by HUDController.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local WingShopScreen = {}

local C = UITheme.Colors
local CARD_ASPECT = 0.6 -- card width / height: 3 cards fill the 1.84-wide body

function WingShopScreen.Build(body, _args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local scroll = Kit.scroll(body, { Name = "Cards", Horizontal = true, Rect = { 0.5, 0.5, 1, 1 } })
	Kit.list(scroll, true)
	local bh = Kit.tap(d, 0.13, 0.95)
	local by = 1 - 0.035 - bh / 2
	local pillY = by - bh / 2 - 0.02 - 0.0425
	local viewTop, viewBottom = 0.255, pillY - 0.0425 - 0.015

	local cards = {}
	for tier, def in WingsConfig.List do
		local row = Kit.row(scroll, "Wing" .. tier, CARD_ASPECT, tier, true)
		local card = UITheme.frame(row, { Name = "Card", Size = UDim2.fromScale(0.94, 0.96), ZIndex = row.ZIndex + 1 })
		UITheme.gradient(card, UITheme.Gradients.Card, 90)
		UITheme.corner(card, 0.07)
		local stroke = UITheme.stroke(card, 0.02, nil, Enum.ApplyStrokeMode.Border)
		UITheme.tile(card, UITheme.Images.Stripes, 0.07, 0.35, card.ZIndex)
		Kit.text(card, { Name = "Title", Text = def.Name, Rect = { 0.5, 0.085, 0.92, 0.11 }, Stroke = 0.1 })
		Kit.text(card, { Name = "Sub", Text = string.format("Speed %d  •  %.1fs flight", def.Speed, def.StaminaSeconds), Rect = { 0.5, 0.17, 0.88, 0.06 }, Stroke = 0.12 })
		Kit.text(card, { Name = "Mult", Text = string.format("x%s Wing Power", tostring(def.WingPowerMult)), Color = C.Gold, Rect = { 0.5, 0.222, 0.8, 0.05 }, Stroke = 0.12 })
		local vf = Kit.viewport(card, "View", { 0.5, (viewTop + viewBottom) / 2, 0.92, viewBottom - viewTop })
		bag.add(Kit.wingPreview(vf, tier))
		local pill = UITheme.pill(card, { Name = "TierPill", Color = C.Plum, Corner = 0.3, Stroke = 0.06, Gloss = false, Text = "Tier " .. tier, TextColor = C.Cash, LabelSize = UDim2.fromScale(0.8, 0.74), ZIndex = card.ZIndex + 2 })
		Kit.place(pill, 0.5, pillY, 0.84, 0.085)
		local btn = Kit.button(card, {
			Name = "Action",
			Text = "",
			Kind = "Slate",
			Rect = { 0.5, by, 0.9, bh },
			ZIndex = card.ZIndex + 3,
			OnActivated = function()
				local c = cards[tier]
				if c.Action == "BuyWing" and not Kit.near(Kit.Hub().WingShop) then
					Kit.Toast("Info", { Text = "Walk to the Wing Shop to buy wings" })
				elseif c.Action then
					Kit.HubAction(c.Action, { Tier = tier })
				end
			end,
		})
		cards[tier] = { Card = card, Stroke = stroke, Button = btn, Row = row, Mode = nil, Action = nil }
	end

	local function setMode(c, mode, text, kind, disabled, icon)
		if c.Mode ~= mode then
			c.Mode = mode
			if icon then
				Kit.buttonIcon(c.Button, icon, nil, 0.9 * CARD_ASPECT / bh)
			else
				Kit.clearButtonIcon(c.Button)
			end
		end
		Kit.setButton(c.Button, text, kind, disabled)
	end

	local function refresh()
		local owned = math.max(1, Kit.Num("WingTier", 1))
		local equipped = Kit.Num("EquippedWingTier", owned)
		local dust = Kit.Num("Stardust", 0)
		for tier, c in cards do
			local def = WingsConfig.List[tier]
			c.Action = nil
			if tier == equipped then
				setMode(c, "Equipped", "EQUIPPED", "Slate", true)
			elseif tier <= owned then
				c.Action = "EquipWing"
				setMode(c, "Equip", "EQUIP", "Lime", false)
			elseif tier == owned + 1 then
				if dust >= def.Cost then
					c.Action = "BuyWing"
					setMode(c, "Buy", UITheme.fmtShort(def.Cost), "Gold", false, "icon_stardust")
				else
					setMode(c, "Short", "NEED " .. UITheme.fmtShort(def.Cost - dust) .. " MORE", "Slate", true)
				end
			else
				setMode(c, "Locked", UITheme.fmtShort(def.Cost), "Slate", true, "icon_lock")
			end
			local on = tier == equipped
			c.Stroke.Color = if on then C.EquippedLime else C.Black
			c.Stroke.Thickness = if on then 0.035 else 0.02
		end
	end
	Kit.watch(bag, nil, { "Stardust", "WingTier", "EquippedWingTier" }, refresh)
	refresh()

	-- start scrolled to the equipped / next card
	task.delay(0.05, function()
		if not scroll.Parent then
			return
		end
		local target = math.clamp(Kit.Num("WingTier", 1), 1, #WingsConfig.List)
		local c = cards[math.max(1, target - 1)]
		if c then
			local x = c.Row.AbsolutePosition.X - scroll.AbsolutePosition.X + scroll.CanvasPosition.X
			scroll.CanvasPosition = Vector2.new(math.max(0, x), 0)
		end
	end)

	return bag.clear
end

return WingShopScreen
