--!nocheck
-- WingShopScreen (S5, Wave 2; REF-184, master prompt 4.3 "Deterministic Wing / Upgrade Shop"): tall pastel cards in one
-- horizontal strip. Day 20 (owner: "why is there a train button on the bottom? ... Why is tehre arrow buttons to go to
-- the next page when all the other games ... use a scroll feature where you can drag"): no pages, no arrows, no TRAIN
-- button. The strip scrolls by touch drag, mouse drag (with momentum) and the wheel, and settles on a card edge; a
-- little more than three cards show on a PC (two on a phone), so the next one peeks in. Each card: bold title + how far
-- they fly, a big static wing picture (Assets.Wings.<Id> framed tight, ~45 % of the
-- card; rotating PetVisualController preview as fallback), plum "Tier N" pill with green text and a full-width bottom
-- button: EQUIPPED (slate), EQUIP (lime, HubAction EquipWing), the price in green on the best pair he can pay for and on no other (HubAction
-- BuyWing; away from the shop it teleports there first; tiers may be skipped), "NEED 1.2K MORE" (slate, disabled) when
-- short of the next one, a grey price on the rest. The equipped card gets the neon-lime border. Results are toasted by HUDController.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig"))
local LuckMath = require(Shared:WaitForChild("LuckMath"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))
local SectionLook = require(script.Parent:WaitForChild("SectionCard")).LOOK

local WingShopScreen = {}
WingShopScreen.Window = { Size = { 0.8, 0.62 } }

local UserInputService = game:GetService("UserInputService")
local TweenService = game:GetService("TweenService")
local RunService = game:GetService("RunService")

local C = UITheme.Colors

function WingShopScreen.Build(body, _args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local money = require(script.Parent:WaitForChild("SkyTreeScreen")).MoneyPill(d, bag) -- (owner, 2026-12-23: "Its also hard to see the cash you have on the UI itself")
	bag.add(RunService.RenderStepped:Connect(money.Fit))
	local nWings = #WingsConfig.List
	-- cards across the window; the fraction is the next card peeking in. Day 20 canvas (owner: "Mobile UI is way too
	-- cramped"): a phone (body under 380 px tall) shows 2.1 wide cards with bigger lines, not 3.2 slivers
	-- cramped"): on a phone (or wherever a 3.2-across card would come out wider than tall) the cards turn sideways: 2.15
	-- across, the wings on the left half, name, stats, tier and the button stacked on the right, all twice the size
	local compact = d.Phone == true or 0.97 * d.H / (d.W / 3.2) < 1
	local SHOWN = if compact then 2.15 elseif d.W / 3.2 >= 200 then 3.2 else 2.2
	-- text rows { centre y, height } for Title, Sub, Mult, and the text column's centre x and width
	local T = if compact then { 0.15, 0.2, 0.32, 0.11, 0.43, 0.095, 0, 0.715, 0.53 } else { 0.075, 0.1, 0.16, 0.06, 0.215, 0.05, 0.25, 0.5, 0.92 }
	local strip = Kit.scroll(body, { Name = "Cards", Horizontal = true, Rect = { 0.5, 0.5, 1, 1 } })
	strip.ScrollBarThickness = 0
	local layout, fitCanvas = Kit.list(strip, true)
	layout.Padding = UDim.new(0, math.floor(d.W * 0.012))
	layout:SetAttribute("OffsetReason", "a share of the window's width: Scale would take it from the canvas, 12 cards long")
	local cardWpx, cardHpx = d.W / SHOWN - layout.Padding.Offset, 0.97 * d.H
	local bh = math.max(if compact then 0.22 else 0.12, (if d.Touch then 46 else 30) / cardHpx)
	local by = 1 - (if compact then 0.06 else 0.035) - bh / 2
	local pillY = by - bh / 2 - 0.02 - 0.0425
	local viewTop, viewBottom = T[7], pillY - 0.0425 - 0.012
	local viewX, viewW, btnW = 0.5, 0.96, 0.9
	if compact then -- the wings fill the left half, top to bottom; the pill and button sit under the text column
		viewTop, viewBottom, viewX, viewW, btnW = 0.06, 0.94, 0.225, 0.44, T[9]
		pillY = (T[5] + T[6] / 2 + by - bh / 2) / 2
	end
	local viewAspect = (viewW * cardWpx) / ((viewBottom - viewTop) * cardHpx)
	-- 2026-12-22: framed at rest, the wings lost their tips at the picture's edge in every beat. The picture is larger than
	-- the box they are fitted into: a little wider on a phone, else 1.4 as tall, and what is above the box passes behind the
	-- words
	local midY, viewH = (viewTop + viewBottom) / 2, viewBottom - viewTop
	local view = if compact then { viewX + 0.01, midY, viewW + 0.03, viewH } else { viewX, midY, 1, 1.4 * viewH }

	local cards, holders = {}, {}
	for tier in WingsConfig.List do
		holders[tier] = Kit.row(strip, "Slot" .. tier, cardWpx / d.H, tier, true)
		holders[tier].Size = UDim2.fromScale(cardWpx / d.W, 1) -- (was 0.3: with 2.15 cards across the aspect then cut the cards to 0.65 tall)
	end
	local function build(tier)
		local def = WingsConfig.List[tier]
		local card = UITheme.frame(holders[tier], { Name = "Wing" .. tier, ZIndex = strip.ZIndex + 1 })
		Kit.place(card, 0.5, 0.5, 1, 0.97)
		-- 2026-12-22 (owner: "make sure no backgrounds are stale solids"): each pair of wings over the section it is made
		-- for, the camera gliding along it (WindowScene.Section). In the evening (owner, of what circled the wings: "it doesnt
		-- look good so scrap that part"; "keep it more simple and traditional"): the figure and the rays round the wings are
		-- gone, and a veil in the section's two colours lies over the whole painting, so the wings are the brightest thing on it
		local pair = SectionLook[tier]
		UITheme.gradient(card, { pair[1], pair[2] }, 90) -- until the painting has loaded
		UITheme.corner(card, 0.07)
		WindowScene.Section(card, tier, 0.07)
		if compact then -- the writing is on the right
			WindowScene.Veil(card, pair, 0.07, 0, { 0, 0.5, 0.4, 0.5, 0.56, 0.34, 1, 0.2 })
		else
			WindowScene.Veil(card, pair, 0.07, 90, { 0, 0.2, 0.2, 0.34, 0.34, 0.5, 0.7, 0.5, 0.84, 0.36, 1, 0.2 })
		end
		local stroke = UITheme.outline(card, { LightAlpha = 0.55, Share = 0.004 }) -- Day 21: dark band + light line (was a black 0.02 stroke)
		UITheme.gloss(card, 0.12)
		Kit.text(card, { Name = "Title", Text = def.Name, Rect = { T[8], T[1], T[9], T[2] }, Stroke = 0.1 })
		-- how far he would fly with them now, trained as he is (owner, 2026-12-29: players of any age should see at once what to buy; until then the speed,
		-- this and the Wing Power), and after his next training: wings far ahead of it fly hardly farther by themselves, so that says what they are worth
		local flies = Kit.text(card, { Name = "Sub", Text = "", Color = C.Gold, Rect = { T[8], T[3], T[9], T[4] * 1.15 }, Stroke = 0.12 })
		local after = Kit.text(card, { Name = "Trained", Text = "", Rect = { T[8], T[5] + T[4] * 0.1, T[9], T[6] }, Stroke = 0.12 })
		-- Day 25 v4 (owner, 2026-12-19: "the wing ones look excellent too. Make sure to put more effort into those"): the
		-- kit's halo behind the wings (Kit.halo), of which their light and the feathers that drift off them stay, more of them
		-- with each tier, in the section's own light colour
		Kit.halo(card, { Power = tier, Color = pair[3], Accent = pair[3], Feather = pair[4], Bloom = 0.34, NoRays = true, NoRings = true }, {
			Position = UDim2.fromScale(viewX, midY),
			Size = if compact then 0.9 else 1,
			By = if compact then nil else "X",
			ZIndex = card.ZIndex + 1,
		})
		local vf = Kit.viewport(card, "View", view)
		bag.add(Kit.wingPicture(vf, tier, viewAspect))
		if not compact and vf.CurrentCamera then
			vf.CurrentCamera.FieldOfView = math.deg(2 * math.atan(1.4 * math.tan(math.rad(15)))) -- Kit's 30 in the taller picture: as large as in their box
		end
		local pill = UITheme.ribbon(card, { Name = "TierPill", Text = "TIER " .. tier, Color = C.Gold, Corner = 0.3, ZIndex = card.ZIndex + 2 })
		Kit.place(pill, T[8], pillY, if compact then T[9] * 0.8 else 0.7, if compact then 0.1 else 0.08)
		local btn = Kit.button(card, {
			Name = "Action",
			Text = "",
			Kind = "Slate",
			TSR = true, -- Day 24: Tap Simulator REBORN's clean button (UITheme.TSRButton)
			Rect = { T[8], by, btnW, bh },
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
		cards[tier] = { Card = card, Flies = flies, After = after, Stroke = stroke, Button = btn, Mode = nil, Action = nil }
	end

	fitCanvas()
	-- dragging: touch drags natively; a mouse drags here, keeps its speed for a moment, and the wheel scrolls sideways.
	-- When the strip comes to rest it settles on the nearest card edge.
	local step = cardWpx + layout.Padding.Offset
	local maxX = function()
		return math.max(0, strip.AbsoluteCanvasSize.X - strip.AbsoluteWindowSize.X)
	end
	local settleTween, lastMove = nil, 0
	local function settle()
		local target = math.clamp(math.floor(strip.CanvasPosition.X / step + 0.5) * step, 0, maxX())
		if settleTween then
			settleTween:Cancel()
		end
		if UITheme.Motion and UITheme.Motion.reduced then
			strip.CanvasPosition = Vector2.new(target, 0)
			return
		end
		settleTween = TweenService:Create(strip, TweenInfo.new(0.35, Enum.EasingStyle.Quint, Enum.EasingDirection.Out), { CanvasPosition = Vector2.new(target, 0) })
		settleTween:Play()
	end
	local dragging, lastX, vel = false, 0, 0
	bag.add(strip.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton1 then
			dragging, lastX, vel = true, input.Position.X, 0
			if settleTween then
				settleTween:Cancel()
			end
		end
	end))
	bag.add(UserInputService.InputChanged:Connect(function(input)
		if dragging and input.UserInputType == Enum.UserInputType.MouseMovement then
			local dx = input.Position.X - lastX
			lastX = input.Position.X
			vel = 0.7 * vel + 0.3 * dx * 60
			strip.CanvasPosition = Vector2.new(math.clamp(strip.CanvasPosition.X - dx, 0, maxX()), 0)
		elseif input.UserInputType == Enum.UserInputType.MouseWheel and api.IsCurrent() then
			local m = UserInputService:GetMouseLocation()
			local p, sz = strip.AbsolutePosition, strip.AbsoluteSize
			if m.X >= p.X and m.X <= p.X + sz.X then
				strip.CanvasPosition = Vector2.new(math.clamp(strip.CanvasPosition.X - input.Position.Z * step * 0.6, 0, maxX()), 0)
				lastMove = os.clock()
			end
		end
	end))
	bag.add(UserInputService.InputEnded:Connect(function(input)
		if dragging and input.UserInputType == Enum.UserInputType.MouseButton1 then
			dragging = false
			lastMove = os.clock()
			-- momentum: glide on with the release speed, then settle
			local v = vel
			local conn
			conn = RunService.RenderStepped:Connect(function(dt)
				v *= math.exp(-dt * 6)
				if math.abs(v) < 40 or dragging or not strip.Parent then
					conn:Disconnect()
					if not dragging and strip.Parent then
						settle()
					end
					return
				end
				strip.CanvasPosition = Vector2.new(math.clamp(strip.CanvasPosition.X - v * dt, 0, maxX()), 0)
			end)
			bag.add(conn)
		end
	end))
	-- a touch drag or a wheel turn ends quietly: settle once the strip has been still for a moment
	bag.add(strip:GetPropertyChangedSignal("CanvasPosition"):Connect(function()
		if not dragging then
			lastMove = os.clock()
		end
	end))
	task.spawn(function()
		local settledAt = 0
		while api.IsCurrent() do
			task.wait(0.1)
			if not dragging and lastMove > settledAt and os.clock() - lastMove > 0.18 then
				settledAt = os.clock()
				settle()
			end
		end
	end)

	local function setMode(c, mode, text, kind, disabled, icon)
		if c.Mode ~= mode then
			c.Mode = mode
			if icon then
				Kit.buttonIcon(c.Button, icon, nil, btnW * cardWpx / (bh * cardHpx))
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
		money.Set(dust)
		local best = 0 -- one green button: the best pair he can pay for
		for tier, def in WingsConfig.List do
			best = if tier > owned and dust >= def.Cost then tier else best
		end
		local trained, pct = Kit.Trained(), Kit.SpeedPct()
		local function meters(tier, level)
			return LuckMath.WholeOneIn((select(2, LuckMath.FlightBudget(tier, 1, level, pct)))) .. " m"
		end
		for tier, c in cards do
			local def = WingsConfig.List[tier]
			c.Flies.Text = "Flies " .. meters(tier, trained)
			c.After.Text = if trained < WorkshopConfig.MaxLevel then "Trained: " .. meters(tier, math.floor(trained) + 1) else ""
			c.Action = nil
			if tier == equipped then
				setMode(c, "Equipped", "EQUIPPED", "Slate", true)
			elseif tier <= owned then
				c.Action = "EquipWing"
				setMode(c, "Equip", "EQUIP", "Cyan", false)
			elseif tier == best then
				c.Action = "BuyWing"
				setMode(c, "Buy", UITheme.fmtShort(def.Cost), "Lime", false, "icon_cash")
			elseif tier == owned + 1 and best == 0 then
				setMode(c, "Short", "NEED $" .. UITheme.fmtShort(def.Cost - dust) .. " MORE", "Slate", true)
			else
				setMode(c, "Later", UITheme.fmtShort(def.Cost), "Slate", true, "icon_cash") -- no lock: whoever has the money may skip to it
			end
			local on = tier == equipped
			c.Stroke.Color = if on then C.EquippedLime else C.Black
			-- Day 21: UITheme.outline keeps the band's pixel width; the equipped card only changes its colour
		end
	end
	Kit.watch(bag, nil, { "Stardust", "WingTier", "EquippedWingTier", "Workshop", "WingPower" }, refresh)

	-- open with the pair to buy in view: the best he can pay for, else the next one (the last cards when all are owned)
	local first = math.clamp(Kit.Num("WingTier", 1), 1, nWings) - 1
	for tier, def in WingsConfig.List do
		first = if tier > first + 2 and Kit.Num("Stardust", 0) >= def.Cost then tier - 2 else first
	end
	task.defer(function()
		strip.CanvasPosition = Vector2.new(math.clamp(first * step, 0, maxX()), 0)
	end)
	-- the cards in view now, the others one a frame once the window stands: all twelve at once held up its opening (2026-12-22)
	local seen = math.ceil(SHOWN)
	local from = math.clamp(first + 1, 1, math.max(1, nWings - seen + 1))
	for tier = from, math.min(nWings, from + seen - 1) do
		build(tier)
	end
	refresh()
	task.delay(0.5, function()
		for off = 1, nWings do
			for _, tier in { from + seen - 1 + off, from - off } do
				if holders[tier] and not cards[tier] and api.IsCurrent() then
					build(tier)
					refresh()
					task.wait()
				end
			end
		end
	end)

	return bag.clear
end

return WingShopScreen
