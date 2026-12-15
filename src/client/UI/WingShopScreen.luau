--!nocheck
-- WingShopScreen (S5, Wave 2; REF-184, master prompt 4.3 "Deterministic Wing / Upgrade Shop"): tall pastel cards,
-- 3 per page (2 on phones), side < > buttons and a page count, so no card is ever clipped. Each card: bold title + speed /
-- stamina subtitle + Wing Power multiplier, a big static wing picture (Assets.Wings.<Id> framed tight, ~45 % of the
-- card; rotating PetVisualController preview as fallback), plum "Tier N" pill with green text and a full-width bottom
-- button: EQUIPPED (slate), EQUIP (lime, HubAction EquipWing), amber stardust cost for the next tier (HubAction
-- BuyWing; away from the shop it teleports there first), "NEED 1.2K MORE" (slate, disabled) when short, locked cost
-- for later tiers. The equipped card gets the neon-lime border. Results are toasted by HUDController.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local WingShopScreen = {}

local C = UITheme.Colors

function WingShopScreen.Build(body, _args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local nWings = #WingsConfig.List
	local th = Kit.tap(d, 0.13)
	local aw = th / d.A -- square side buttons (body-width fraction)
	local areaW = 1 - 2 * (aw + 0.015)
	local PER_PAGE = if areaW * d.W / 3 >= 140 then 3 else 2 -- phones: 2 wider cards so names fit
	local pages = math.ceil(nWings / PER_PAGE)
	local page = 1
	local area = Kit.box(body, "Cards", { 0.5, 0.47, areaW, 0.94 })
	local dots = Kit.text(body, { Name = "Page", Text = "", Rect = { 0.5, 0.97, 0.3, 0.05 }, Stroke = 0.12 })
	local cardWpx, cardHpx = areaW * d.W / PER_PAGE * 0.94, 0.94 * 0.97 * d.H
	local bh = math.max(0.12, (if d.Touch then 46 else 30) / cardHpx)
	local by = 1 - 0.035 - bh / 2
	local pillY = by - bh / 2 - 0.02 - 0.0425
	local viewTop, viewBottom = 0.25, pillY - 0.0425 - 0.012
	local viewAspect = (0.96 * cardWpx) / ((viewBottom - viewTop) * cardHpx)

	local cards = {}
	local TIER_KIND = { "Sky", "Pink", "Cyan", "Purple", "Slate", "Gold" } -- banner colour per wing tier
	for tier, def in WingsConfig.List do
		local slot = (tier - 1) % PER_PAGE
		local card = UITheme.frame(area, { Name = "Wing" .. tier, ZIndex = area.ZIndex + 1 })
		Kit.place(card, (slot + 0.5) / PER_PAGE, 0.5, 0.94 / PER_PAGE, 0.97)
		-- REF-185 promo banner: a saturated per-tier gradient with a star overlay and a glow behind the wings
		local pair = UITheme.Gradients[TIER_KIND[tier] or "Sky"]
		UITheme.gradient(card, { UITheme.shade(pair[1], 0.1), UITheme.shade(pair[2], -0.12) }, 90)
		UITheme.corner(card, 0.07)
		local stroke = UITheme.stroke(card, 0.02, nil, Enum.ApplyStrokeMode.Border)
		UITheme.tile(card, UITheme.Images.Stars, 0.14, 0.2, card.ZIndex)
		UITheme.gloss(card, 0.12)
		Kit.text(card, { Name = "Title", Text = def.Name, Rect = { 0.5, 0.075, 0.92, 0.1 }, Stroke = 0.1 })
		Kit.text(card, { Name = "Sub", Text = string.format("Speed %d  •  %.1fs flight", def.Speed, def.StaminaSeconds), Rect = { 0.5, 0.16, 0.9, 0.06 }, Stroke = 0.12 })
		Kit.text(card, { Name = "Mult", Text = string.format("x%s Wing Power", tostring(def.WingPowerMult)), Color = C.Gold, Rect = { 0.5, 0.215, 0.8, 0.05 }, Stroke = 0.12 })
		-- Day 6: a slow sunburst behind the wings and a shaded rim, so the card has depth
		UITheme.rays(card, { Alpha = 0.2, Size = 1.0, By = "X", Position = UDim2.fromScale(0.5, (viewTop + viewBottom) / 2), Spin = 80, ZIndex = card.ZIndex + 1 })
		UITheme.innerShade(card, 0.3, 0.1)
		UITheme.glow(card, UDim2.fromScale(0.5, (viewTop + viewBottom) / 2), UDim2.fromScale(1.1, (viewBottom - viewTop) * 1.1), C.White, 0.6, card.ZIndex + 1)
		local vf = Kit.viewport(card, "View", { 0.5, (viewTop + viewBottom) / 2, 0.96, viewBottom - viewTop })
		bag.add(Kit.wingPicture(vf, tier, viewAspect))
		local pill = UITheme.ribbon(card, { Name = "TierPill", Text = "TIER " .. tier, Color = C.Gold, Corner = 0.3, ZIndex = card.ZIndex + 2 })
		Kit.place(pill, 0.5, pillY, 0.7, 0.08)
		pill.Rotation = -4 -- REF-185 angled tier badge
		local btn = Kit.button(card, {
			Name = "Action",
			Text = "",
			Kind = "Slate",
			Rect = { 0.5, by, 0.9, bh },
			ZIndex = card.ZIndex + 3,
			OnActivated = function()
				local c = cards[tier]
				if c.Action == "BuyWing" and not Kit.near(Kit.Hub().WingShop) then
					Kit.goTo("WingShop", function()
						Kit.HubAction("BuyWing", { Tier = tier })
					end)
				elseif c.Action then
					Kit.HubAction(c.Action, { Tier = tier })
				end
			end,
		})
		cards[tier] = { Card = card, Stroke = stroke, Button = btn, Mode = nil, Action = nil }
	end

	local prev, nextB -- page buttons (created below)
	local function showPage(n)
		page = math.clamp(n, 1, pages)
		for tier, c in cards do
			c.Card.Visible = (tier - 1) // PER_PAGE + 1 == page
		end
		dots.Text = string.format("%d / %d", page, pages)
		Kit.setButton(prev, nil, if page > 1 then "Sky" else "Slate", page <= 1)
		Kit.setButton(nextB, nil, if page < pages then "Sky" else "Slate", page >= pages)
	end
	prev = Kit.button(body, { Name = "Prev", Text = "<", Kind = "Sky", Rect = { aw / 2 + 0.005, 0.47, aw, th }, OnActivated = function()
		showPage(page - 1)
	end })
	nextB = Kit.button(body, { Name = "Next", Text = ">", Kind = "Sky", Rect = { 1 - aw / 2 - 0.005, 0.47, aw, th }, OnActivated = function()
		showPage(page + 1)
	end })

	-- Day 9: training from here, under the next-page arrow: teleport (Day 15: to the own pen's pad), start training, close
	local trainY = 0.95 - th * 1.45
	if trainY - th * 0.4 > 0.47 + th / 2 then -- a short phone has no room between the two buttons
		UITheme.icon(body, "icon_wingpower", { Name = "TrainIcon", Size = UDim2.fromScale(aw, th * 0.8), Position = UDim2.fromScale(1 - aw / 2 - 0.005, trainY), ZIndex = body.ZIndex + 2 })
	end
	Kit.button(body, { Name = "Train", Text = "TRAIN", Kind = "Cyan", Rect = { 1 - aw / 2 - 0.005, 0.95 - th / 2, aw, th }, OnActivated = function()
		api.Close()
		Kit.goTo("Train", function()
			Kit.HubAction("Train", { On = true })
		end)
	end })

	local function setMode(c, mode, text, kind, disabled, icon)
		if c.Mode ~= mode then
			c.Mode = mode
			if icon then
				Kit.buttonIcon(c.Button, icon, nil, 0.9 * cardWpx / (bh * cardHpx))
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
				setMode(c, "Equip", "EQUIP", "Cyan", false)
			elseif tier == owned + 1 then
				if dust >= def.Cost then
					c.Action = "BuyWing"
					setMode(c, "Buy", UITheme.fmtShort(def.Cost), "Lime", false, "icon_stardust")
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

	-- open on the page with the next wing to buy (or the last page when all are owned)
	showPage((math.clamp(Kit.Num("WingTier", 1) + 1, 1, nWings) - 1) // PER_PAGE + 1)

	return bag.clear
end

return WingShopScreen
