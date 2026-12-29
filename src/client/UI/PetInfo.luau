--!nocheck
-- PetInfo (owner, 2026-12-29: "let the players view the capybaras stats before purchase"): what a pet that is only sold can do, before one
-- buys it. At the left the pet itself, alive, in its tier's moving world, with the money it would make for him right now; at the right its
-- share and its perks (PetsConfig.Perks), one line each. Opened from the Release Bundle's card, the Winter Egg's creatures and Boreas' shop.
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

local PetInfo = {}

local C = UITheme.Colors
local INK = Color3.fromRGB(8, 14, 40)
local GOLD = Color3.fromRGB(255, 226, 96)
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
	local wide = math.min(0.94 * W, 1.62 * h)
	local box, _, dim = Kit.overlay(body, { Name = "PetInfoCard", W = wide / W / 1.04, H = h / H / 1.04 })
	local function rect(x, y, w, hh)
		return { (x + w / 2) / wide, (y + hh / 2) / h, w / wide, hh / h }
	end
	local pair = { Kit.rarityColor(def.Rarity):Lerp(C.White, 0.12), UITheme.shade(Kit.rarityColor(def.Rarity), 0.5) }
	box.UIGradient.Color = Kit.slabSeq(pair)
	Kit.ownEdge(box, pair)

	local column = nil
	local function close()
		if shut ~= close then
			return
		end
		shut = nil
		column.Stop()
		gui:Destroy()
		lp:SetAttribute("UIModalOpen", ScreenManager.IsOpen() == true)
	end
	shut = close
	dim.Activated:Connect(close) -- the box is Active: only a tap beside it

	local m = 0.035 * h
	local cw = 0.4 * wide
	local tile = UITheme.frame(box, { Name = "Pet", Color = C.White, ZIndex = box.ZIndex + 3 })
	Kit.place(tile, table.unpack(rect(m, m, cw, h - 2 * m)))
	column = CallBackCard.Column(tile, { SpeciesId = species, Rarity = def.Rarity, SizeTier = "Normal", MutMod = "None" }, cw, h - 2 * m)

	local bar = math.max(0.12 * h, 40)
	local x0 = cw + 2 * m
	local rw = wide - x0 - m
	local x = Kit.button(box, { Name = "Close", Text = "X", Kind = "Red", TSR = true, Rect = rect(wide - m - bar, m, bar, bar), OnActivated = close })
	local least = Instance.new("UISizeConstraint")
	least.MinSize = Vector2.new(44, 40)
	least.Parent = x
	Kit.text(box, { Name = "Title", Text = "STATS", Rect = rect(x0, m, rw - bar - m, bar), Stroke = 0.13, XAlign = Enum.TextXAlignment.Left }):SetAttribute("SculptGlow", true)

	-- one dark line a perk: its picture, its name big, what it does
	local perks = PetsConfig.Perks(def)
	local foot = if o and o.Buy then math.max(0.15 * h, 46) else 0
	local top = 2 * m + bar
	local room = h - top - m - (if foot > 0 then foot + m else 0)
	local gap = 0.6 * m
	local rh = math.min((room - gap * (#perks - 1)) / #perks, 0.24 * h)
	for i, p in perks do
		local row = UITheme.frame(box, { Name = "Perk" .. i, Color = INK, Transparency = 0.5, ZIndex = box.ZIndex + 3 })
		Kit.place(row, table.unpack(rect(x0, top + (i - 1) * (rh + gap), rw, rh)))
		UITheme.corner(row, 0.22)
		local side = 0.78 * rh / rw
		UITheme.icon(row, p.Icon, { Name = "Icon", Size = UDim2.fromScale(side, 0.78), Position = UDim2.fromScale(0.02 + side / 2, 0.5), ZIndex = row.ZIndex + 1 })
		local tx = 0.045 + side
		local tw = 0.975 - tx
		local name = Kit.text(row, { Name = "Name", Text = p.Title, Rect = { tx + tw / 2, 0.29, tw, 0.42 }, ZIndex = row.ZIndex + 1, Stroke = 0.13, XAlign = Enum.TextXAlignment.Left })
		name.TextColor3 = GOLD
		Kit.text(row, { Name = "Text", Text = p.Text, Rect = { tx + tw / 2, 0.7, tw, 0.42 }, ZIndex = row.ZIndex + 1, Stroke = 0.11, XAlign = Enum.TextXAlignment.Left })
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
	if not (UITheme.Motion and UITheme.Motion.reduced) then
		local home = box.Position
		box.Position = home + UDim2.fromScale(0, 0.03)
		TweenService:Create(box, TweenInfo.new(0.3, Enum.EasingStyle.Back), { Position = home }):Play()
	end
	return close
end

return PetInfo
