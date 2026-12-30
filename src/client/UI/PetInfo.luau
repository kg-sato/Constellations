--!nocheck
-- PetInfo (owner, 2026-12-29: "let the players view the capybaras stats before purchase"): what a pet that is only sold can do, before one
-- buys it. At the left the pet itself, alive, in its tier's moving world, with the money it would make for him right now; at the right its
-- share and its perks (PetsConfig.Perks), one card each. Opened from the Release Bundle's card, the Winter Egg's creatures and Boreas' shop.
-- 2026-12-29 (owner: "make the shop pet card that lets you view stats higher quality like the others too"): it wears the world of the card it
-- comes from (the bundle's sky with its clouds, the Winter Egg's northern lights), a perk is a card of the Shop with its own colour and sign.
--   PetInfo.Open(speciesId, { Text = the button's words, Buy = fn }?) -> close()
-- Its own ScreenGui over the windows, like UI/CallBackCard.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local UI = script.Parent
local Kit = require(UI:WaitForChild("ScreenKit"))
local CallBackCard = require(UI:WaitForChild("CallBackCard"))
local ScreenManager = require(UI:WaitForChild("ScreenManager"))
local WindowScene = require(UI:WaitForChild("WindowScene"))

local PetInfo = {}

local C = UITheme.Colors
local hex = Color3.fromHex
local SKY = { hex("#79D3FF"), hex("#4637EC") } -- the Release Bundle's card
local FROST = { hex("#5B7DFF"), hex("#2A2F9E") } -- the Winter Egg's
local CORNER = 0.04
-- a perk's card, by its picture: the faces and signs of the Shop's cards of the same thing
local LOOK = {
	icon_cash_bag = { hex("#A4FF6E"), hex("#10AE5A"), "pat_money" },
	icon_friends = { hex("#FF74DA"), hex("#7A2BFF"), "pat_paw" },
	icon_star = { hex("#C894FF"), hex("#4B33E8"), "pat_sky" },
	icon_snowflake = { hex("#6AD8FF"), hex("#1E63E8"), "icon_snowflake" },
}
local shut = nil -- closes the one that is open

function PetInfo.Open(species, o)
	local def = PetsConfig.Get(species)
	if not def then
		return nil
	end
	if shut then
		shut()
	end
	local lp = Players.LocalPlayer
	local gui = UITheme.screenGui(lp:WaitForChild("PlayerGui"), "PetInfoUI", 42)
	local body = UITheme.frame(gui, { Name = "Body", Transparency = 1 })
	local W, H = gui.AbsoluteSize.X, gui.AbsoluteSize.Y
	local small = H < 480
	local h = if small then 0.95 * H else math.min(0.7 * H, 0.5 * W)
	local wide = math.min(0.94 * W, (if small then 2.05 else 1.62) * h) -- a phone has room at the sides: larger words
	local box, _, dim = Kit.overlay(body, { Name = "PetInfoCard", W = wide / W / 1.04, H = h / H / 1.04 })
	local function rect(x, y, w, hh)
		return { (x + w / 2) / wide, (y + hh / 2) / h, w / wide, hh / h }
	end
	local m = 0.035 * h
	local cw = math.min(0.4 * wide, 0.66 * h)
	local frost = not def.Friend -- all but the capybara come with the winter
	local pair = if frost then FROST else SKY
	box.UIGradient.Color = Kit.slabSeq(pair)
	Kit.ownEdge(box, pair)
	local world = frost and WindowScene.Mount(box, "Egg", CORNER)
	if not world then
		local art = Kit.artLayer(box, CORNER)
		Kit.featherTile(art, wide, h, 0.15 * h)
		UITheme.rays(art, { Alpha = 0.3, Size = 2.2, Position = UDim2.fromScale((m + cw / 2) / wide, 0.4), Spin = 38, ZIndex = art.ZIndex })
		for i, q in { { "ui_cloud_a", 0.36, 1.0, 0.5, 0.3 }, { "ui_cloud_b", 0.97, 0.98, 0.5, 0.3 }, { "ui_cloud_bank", 0.66, 1.0, 0.8, 0.32 } } do
			local im = Kit.artImage(art, "Cloud" .. i, UITheme.asset(q[1]) or "", art.ZIndex + 1)
			im.Position, im.Size, im.ScaleType = UDim2.fromScale(q[2], q[3]), UDim2.fromScale(q[4], q[5]), Enum.ScaleType.Fit
			Kit.loop(im, 2.6 + i * 0.5, { Position = UDim2.fromScale(q[2] + (if i == 1 then -0.012 else 0.012), q[3] - 0.015) })
		end
	end

	local column = nil
	local function close()
		if shut ~= close then
			return
		end
		shut = nil
		column.Stop()
		if world then
			world.Destroy()
		end
		gui:Destroy()
		lp:SetAttribute("UIModalOpen", ScreenManager.IsOpen() == true)
	end
	shut = close
	dim.Activated:Connect(close) -- the box is Active: only a tap beside it

	local tile = UITheme.frame(box, { Name = "Pet", Color = C.White, ZIndex = box.ZIndex + 3 })
	Kit.place(tile, table.unpack(rect(m, m, cw, h - 2 * m)))
	column = CallBackCard.Column(tile, { SpeciesId = species, Rarity = def.Rarity, SizeTier = "Normal", MutMod = "None" }, cw, h - 2 * m)
	Kit.halo(tile, Kit.HALO[def.Rarity], { Position = UDim2.fromScale(0.5, 0.345), Size = 0.96, By = "X", ZIndex = tile.ZIndex + 17 }) -- as behind it on the bundle's card

	local bar = math.max(0.12 * h, 40)
	local x0 = cw + 2 * m
	local rw = wide - x0 - m
	local x = Kit.button(box, { Name = "Close", Text = "X", Kind = "Red", TSR = true, Rect = rect(wide - m - bar, m, bar, bar), OnActivated = close })
	local least = Instance.new("UISizeConstraint")
	least.MinSize = Vector2.new(44, 40)
	least.Parent = x
	Kit.text(box, { Name = "Title", Text = "STATS", Rect = rect(x0, m, rw - bar - m, bar), Stroke = 0.13, XAlign = Enum.TextXAlignment.Left }):SetAttribute("SculptGlow", true)

	-- a card a perk: its picture, its name big, what it does
	local perks = PetsConfig.Perks(def)
	local foot = if o and o.Buy then math.max(0.15 * h, 46) else 0
	local top = 2 * m + bar
	local room = h - top - m - (if foot > 0 then foot + m else 0)
	local gap = 0.7 * m
	local rh = (room - gap * (#perks - 1)) / #perks
	local moves = not (UITheme.Motion and UITheme.Motion.reduced)
	for i, p in perks do
		local look = LOOK[p.Icon]
		local row = Kit.face(box, rect(x0, top + (i - 1) * (rh + gap), rw, rh), look, rw, rh, nil, nil, 0.13, math.max(40, 0.13 * h), look[3])
		row.Name, row.ZIndex = "Perk" .. i, box.ZIndex + 3
		local side = math.min(0.86 * rh, 0.25 * rw)
		local pic = Kit.box(row, "Picture", { 0.03 + side / rw / 2, 0.5, side / rw, side / rh }, row.ZIndex + 2)
		UITheme.glow(pic, UDim2.fromScale(0.5, 0.55), UDim2.fromScale(1.7, 1.7), Kit.deep(look[2]), 0.55, 1)
		local icon = UITheme.icon(pic, p.Icon, { Name = "Icon", Size = UDim2.fromScale(1, 1), ZIndex = 2 })
		Kit.loop(icon, 1.2 + 0.15 * i, { Position = UDim2.fromScale(0.5, 0.46) })
		local tx = 0.055 + side / rw
		local tw = 0.97 - tx
		local name = Kit.text(row, { Name = "Name", Text = p.Title, Rect = { tx + tw / 2, if small then 0.31 else 0.29, tw, if small then 0.54 else 0.42 }, ZIndex = row.ZIndex + 2, Stroke = 0.14, XAlign = Enum.TextXAlignment.Left })
		name:SetAttribute("SculptGlow", true)
		Kit.text(row, { Name = "Text", Text = p.Text, Rect = { tx + tw / 2, if small then 0.755 else 0.7, tw, if small then 0.34 else 0.42 }, ZIndex = row.ZIndex + 2, Stroke = 0.12, XAlign = Enum.TextXAlignment.Left })
		if moves then -- one after another, from the right
			local to = row.Position
			row.Visible = false
			task.delay(0.16 + 0.13 * i, function()
				if row.Parent then
					row.Visible, row.Position = true, to + UDim2.fromScale(0.12, 0)
					TweenService:Create(row, TweenInfo.new(0.34, Enum.EasingStyle.Back), { Position = to }):Play()
					Kit.Sfx("UIClick")
				end
			end)
		end
	end
	if foot > 0 then
		local buy = Kit.button(box, { Name = "Buy", Text = o.Text, Kind = "LimeTSR", TSR = true, Rect = rect(x0, h - m - foot, rw, foot), OnActivated = function()
			close()
			o.Buy()
		end })
		UITheme.shine(buy, { Alpha = 0.4 })
	end

	lp:SetAttribute("UIModalOpen", true)
	column.Start(false)
	if moves then
		local home = box.Position
		box.Position = home + UDim2.fromScale(0, 0.03)
		TweenService:Create(box, TweenInfo.new(0.3, Enum.EasingStyle.Back), { Position = home }):Play()
	end
	return close
end

return PetInfo
