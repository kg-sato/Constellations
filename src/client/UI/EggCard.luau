--!nocheck
-- EggCard (2026-12-27, docs/WINTER_EGG.md): the Winter Egg for sale. One wide card, the same on the Shop's first page and at the top of
-- Frostfall's window: the egg turns in the middle, the six creatures stand on both sides of it with their percent, the ODDS button
-- (UI/OddsCard) and the prices of 1, 3 and 10 eggs. Behind it a winter night with northern lights (WindowScene "Egg").
--   Shown() -> boolean                  only while Frostfall runs, never where Roblox does not allow paid random items (or has not said), and in
--                                       the published game not before all three products exist on the site (ShopConfig's Ids)
--   Mount(parent, rect, w, h, o)        w, h = the card in px. o = { Bag, IsCurrent, Body = the window's body, TapPx = the least height of a button }
-- A buy goes the way of every product (HubAction PromptPurchase); the server refuses it again by the same two rules.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local OddsCard = require(script.Parent:WaitForChild("OddsCard"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))

local EggCard = {}

local PAIR = { Color3.fromHex("#5B7DFF"), Color3.fromHex("#2A2F9E") }
local CORNER = 0.085 -- the Shop's cards
local ROBUX = utf8.char(0xE002)
local PACKS = { { "WinterEgg1", "1 Egg" }, { "WinterEgg3", "3 Eggs" }, { "WinterEgg10", "10 Eggs" } }

function EggCard.Shown()
	for _, p in ShopConfig.Products do
		if EventsConfig.WinterEgg.Eggs[p.Key] and (not p.On or p.Id == 0 and not RunService:IsStudio()) then
			return false
		end
	end
	return EventsConfig.FrostState(workspace:GetServerTimeNow()).Live and Kit.Attr("RandomItemsRestricted") == false
end

function EggCard.Mount(parent, rect, w, h, o)
	local f = Kit.slab(parent, { Name = "WinterEgg", Rect = rect, Pair = PAIR, Corner = CORNER, ZIndex = parent.ZIndex + 1 })
	Kit.ownEdge(f, PAIR)
	local world = WindowScene.Mount(f, "Egg", CORNER)
	if world then
		o.Bag.add(world.Destroy)
	end
	local z = f.ZIndex + 2
	local bh = math.max(0.17, o.TapPx / h) -- a price button
	local cap = math.max(0.095, 17 / h) -- the line over them
	local ty, th = 0.05, math.max(0.17, 26 / h) -- the head's line

	local title = Kit.text(f, { Name = "Title", Text = "WINTER EGG", Rect = { 0.19, ty + th / 2, 0.32, th }, ZIndex = z + 4, Stroke = 0.15 })
	title.TextXAlignment = Enum.TextXAlignment.Left
	title:SetAttribute("SculptGlow", true)
	local ow = math.max(0.1, 66 / w)
	OddsCard.Pill(f, { 0.975 - ow / 2, ty + th / 2, ow, math.max(0.14, 30 / h) }, z + 4, function()
		OddsCard.Open(o.Body)
	end)
	Kit.text(f, { Name = "Line", Text = "Luck does not change these chances", Rect = { 0.5, 0.935 - bh - cap / 2, 0.8, cap }, ZIndex = z + 4, Stroke = 0.12 })

	-- the creatures, the commonest at the left end, the rarest at the right; the egg between them, over the card's upper edge
	local y0, y1 = ty + th + 0.03, 0.955 - bh - cap - 0.05
	local ch = y1 - y0
	local egg = math.min(0.19, 1.6 * ch * h / w)
	local gap = 0.009
	local cw = math.min((0.965 - egg - 6 * gap) / 6, 1.25 * ch * h / w)
	local hatch = EventsConfig.WinterEgg.Hatch
	task.spawn(function() -- the models are the heaviest part of the opening: one a frame, the egg first
		task.wait()
		if not o.IsCurrent() then
			return
		end
		local ph = y1 + 0.17
		local vf = Kit.viewport(f, "Egg", { 0.5, y1 + 0.05 - ph / 2, ph * h / w, ph }, z + 6)
		if Kit.assetPicture(vf, "Pets", "WinterEgg") then
			Kit.popOut(vf, { Grow = 0.022 })
			local cam = vf.CurrentCamera
			local from, light = cam.CFrame, vf.LightDirection
			if not (UITheme.Motion and UITheme.Motion.reduced) then
				o.Bag.add(RunService.RenderStepped:Connect(function() -- the camera goes round it with its light: the picture is an egg that turns
					local turn = CFrame.Angles(0, -0.6 * os.clock(), 0)
					cam.CFrame = turn * from
					vf.LightDirection = turn * light
				end))
			end
		end
		for i, one in hatch do
			task.wait()
			if not o.IsCurrent() then
				return
			end
			local side = if i <= 3 then -1 else 1
			local k = if i <= 3 then 3 - i else i - 4 -- 0 = beside the egg
			o.Bag.add(OddsCard.Tile(f, one, { 0.5 + side * (egg / 2 + gap + cw / 2 + k * (cw + gap)), (y0 + y1) / 2, cw, ch }, { Px = { cw * w, ch * h }, Rise = true }))
		end
	end)

	local bw = 0.27
	for i, pack in PACKS do
		local x = 0.5 + (i - 2) * (bw + 0.025)
		local lock = 0
		local b = Kit.button(f, { Name = pack[1], Text = "", Kind = "LimeTSR", TSR = true, Corner = 0.3, Rect = { x, 0.955 - bh / 2, bw, bh }, ZIndex = z + 8, OnActivated = function()
			if os.clock() >= lock then
				lock = os.clock() + 1.5 -- a double tap asks once
				Kit.Sfx("UIClick")
				Kit.HubAction("PromptPurchase", { Kind = "Product", Key = pack[1] })
			end
		end })
		UITheme.shine(b, { Alpha = 0.4, Every = 3.2 + 0.7 * i })
		Kit.ProductPrice(pack[1], function(price)
			if b.Parent then
				Kit.setButton(b, pack[2] .. "   " .. ROBUX .. " " .. UITheme.fmt(price))
			end
		end)
	end
	return f
end

return EggCard
