--!nocheck
-- AdminScreen (owner, 2027-01-01: "add a admin panel sometime soon so i can just give myself certain numbers to test stuff"): the maker's own
-- window; a row at the top of his Settings opens it, nobody else has that row, and the server (Systems/AdminServer) takes its word from nobody else.
-- A row per number: what it is now, a box for what it shall be ("5K", "2.5M", "1e9"), SET (or Enter). Then pets by name, and buttons.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig"))
local ShopConfig = require(Config:WaitForChild("ShopConfig"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))

local AdminScreen = {}
AdminScreen.Window = { Look = "TSR" }

local C = UITheme.Colors
local hex = Color3.fromHex
local lp = Players.LocalPlayer
local BLUE, GREEN, PINK, GOLD = { hex("#8AE8FF"), hex("#2C68F5") }, { hex("#A4FF6E"), hex("#10AE5A") }, { hex("#FF74DA"), hex("#7A2BFF") }, { hex("#FFE55C"), hex("#FF8F1F") }

local function saved(key)
	return function(profile)
		return UITheme.fmtShort(profile[key])
	end
end
local function level(key)
	return function(profile)
		return tostring((profile.Levels or {})[key] or 0) .. " of " .. #ShopConfig.LadderByKey[key].Costs
	end
end
local NUMBERS = {
	{ Do = "Stardust", Text = "Money", Face = GREEN, Now = function() return UITheme.fmtShort(lp:GetAttribute("Stardust")) end },
	{ Do = "WingPower", Text = "Wing Power", Face = GREEN, Now = function() return UITheme.fmtShort(lp:GetAttribute("WingPower")) end },
	{ Do = "Snowflakes", Text = "Snowflakes", Face = GREEN, Now = saved("Snowflakes") },
	{ Do = "SaveAll", Text = "Save All 3", Face = GREEN, Now = saved("SaveAllCredits") },
	{ Do = "Luck", Text = "Extra Luck", Face = GREEN, Hint = "how much more", Now = function() return string.format("x%.1f", lp:GetAttribute("EffectiveLuck") or 1) end },
	{ Do = "Section", Text = "Best Section", Face = BLUE, Hint = "0 to 16", Now = function() return tostring(lp:GetAttribute("BestZone") or 0) .. " of 16" end },
	{ Do = "Wings", Text = "Wings", Face = BLUE, Hint = "1 to 16", Now = function() return tostring(lp:GetAttribute("WingTier") or 1) .. " of 16" end },
	{ Do = "Training", Text = "Training Level", Face = BLUE, Hint = "0 to 16", Now = function() return tostring(WorkshopConfig.Levels(lp:GetAttribute("Workshop")).Wings) .. " of 16" end },
	{ Do = "Pen", Text = "Better Pen", Face = BLUE, Hint = "0 to 8", Now = level("Income") },
	{ Do = "Tree", Text = "Sky Tree", Face = BLUE, Hint = "0 to 16", Now = level("Luck") },
}
local TIMES = { K = 1e3, M = 1e6, B = 1e9, T = 1e12 }

-- "5K", "$2.5M", "1,000", "1e9" -> a number, nil when it is none
function AdminScreen.Number(text)
	local s = string.upper((string.gsub(text, "[%s,%$]", "")))
	local plain = tonumber(s)
	if not plain then
		local n, unit = string.match(s, "^([%d%.]+)(%a)$")
		plain = if n and TIMES[unit] and tonumber(n) then tonumber(n) * TIMES[unit] else nil
	end
	return if plain and plain == plain and plain >= 0 and plain <= 1e15 then plain else nil
end

local function bare(s)
	return string.lower((string.gsub(s, "[^%a%d]", "")))
end
-- "storm dragon, huge, golden" -> { Id, Size, Mut }, nil when no pet begins like that
function AdminScreen.Pet(text)
	local out = {}
	for i, word in string.split(text, ",") do
		local w = bare(word)
		if i == 1 then
			for _, whole in { true, false } do
				for _, def in PetsConfig.List do
					local names = { bare(def.Name), bare(def.Id) }
					if not out.Id and w ~= "" and (if whole then table.find(names, w) else string.find(names[1], w, 1, true) == 1) then
						out.Id = def.Id
					end
				end
			end
		else
			for field, list in { Size = PetsConfig.Sizes, Mut = PetsConfig.Mutations } do
				for key in list do
					out[field] = if bare(key) == w then key else out[field]
				end
			end
		end
	end
	return if out.Id then out else nil
end

function AdminScreen.Build(body, _args, api)
	local d = api.Dims
	local bag = Kit.bag()
	local state = Kit.State()
	local scroll = Kit.scroll(body, { Name = "List", Rect = { 0.5, 0.5, 1, 1 } })
	local _, fitCanvas = Kit.list(scroll)
	local rowPx = math.max(d.H * 0.14, if d.Touch then 70 else 40)
	local order = 0

	local function card(name, text, face)
		order += 1
		local row = Kit.row(scroll, name, d.W / rowPx, order)
		local c = Kit.face(row, { 0.5, 0.5, 0.97, 0.88 }, face, 0.97 * d.W, 0.88 * rowPx, nil, nil, 0.2, rowPx * 0.9)
		local z = c.ZIndex + 2
		Kit.text(c, { Name = "Name", Text = text, Rect = { 0.15, 0.5, 0.25, 0.5 }, XAlign = Enum.TextXAlignment.Left, ZIndex = z })
		return c, z
	end
	local function box(parent, rect, hint, z)
		local b = Instance.new("TextBox")
		b.Name, b.Text, b.PlaceholderText, b.ClearTextOnFocus = "Box", "", hint, true
		b.AnchorPoint, b.Font, b.TextScaled, b.ZIndex = Kit.CENTER, UITheme.Font, true, z
		b.BackgroundColor3, b.BackgroundTransparency, b.BorderSizePixel = C.Black, 0.35, 0
		b.TextColor3, b.PlaceholderColor3 = C.White, C.Silver
		Kit.place(b, rect[1], rect[2], rect[3], rect[4])
		UITheme.corner(b, 0.25)
		local pad = Instance.new("UIPadding")
		pad.PaddingLeft, pad.PaddingRight, pad.PaddingTop, pad.PaddingBottom = UDim.new(0.04, 0), UDim.new(0.04, 0), UDim.new(0.14, 0), UDim.new(0.14, 0)
		pad.Parent = b
		b.Parent = parent
		return b
	end
	local function button(parent, text, kind, rect, z, fn)
		return UITheme.candyButton(parent, { Name = text, Text = text, Kind = kind, TSR = true, Size = UDim2.fromScale(rect[3], rect[4]), Position = UDim2.fromScale(rect[1], rect[2]), ZIndex = z, OnActivated = fn })
	end
	local function send(payload)
		Kit.Sfx("UIClick")
		Kit.HubAction("Admin", payload)
	end

	local shows = {}
	for _, n in NUMBERS do
		local c, z = card(n.Do, n.Text, n.Face)
		shows[n] = Kit.text(c, { Name = "Now", Text = "", Color = C.Gold, Rect = { 0.4, 0.5, 0.22, 0.44 }, ZIndex = z })
		local b = box(c, { 0.66, 0.5, 0.26, 0.72 }, n.Hint or "5K, 2M, 1B", z)
		local function set()
			local v = AdminScreen.Number(b.Text)
			if v then
				b.Text = ""
				send({ Do = n.Do, Value = v })
			elseif b.Text ~= "" then
				state.Toast("Error", { Text = "Type a number like 500, 5K, 2M or 1B" })
			end
		end
		b.FocusLost:Connect(function(enter)
			if enter then
				set()
			end
		end)
		button(c, "Set", "Lime", { 0.9, 0.5, 0.15, 0.72 }, z, set)
	end

	do
		local c, z = card("Pet", "Give Pet", PINK)
		local b = box(c, { 0.52, 0.5, 0.5, 0.72 }, "storm dragon, huge, golden", z)
		local function give()
			local pet = AdminScreen.Pet(b.Text)
			if pet then
				send({ Do = "Pet", Id = pet.Id, Size = pet.Size, Mut = pet.Mut })
			elseif b.Text ~= "" then
				state.Toast("Error", { Text = "No pet begins with that name" })
			end
		end
		b.ClearTextOnFocus = false
		b.FocusLost:Connect(function(enter)
			if enter then
				give()
			end
		end)
		button(c, "Give", "Lime", { 0.9, 0.5, 0.15, 0.72 }, z, give)
	end
	local function buttons(name, text, face, list) -- { { text, kind, payload or function } ... } from left to right
		local c, z = card(name, text, face)
		local from, gap = 0.3, 0.012
		local w = (0.975 - from - gap * (#list - 1)) / #list
		for i, q in list do
			button(c, q[1], q[2], { from + w / 2 + (i - 1) * (w + gap), 0.5, w, 0.72 }, z, if type(q[3]) == "function" then q[3] else function()
				send(q[3])
			end)
		end
	end
	local events = {}
	for _, m in EventsConfig.Major do
		table.insert(events, { m.Name, "Sky", { Do = "Event", Id = m.Id } })
	end
	buttons("Events", "Start Event", GOLD, events)
	buttons("Gifts", "Ready Now", GOLD, { { "All Rewards", "Lime", { Do = "Rewards" } }, { "15 Min Boosts", "Lime", { Do = "Boosts" } } })
	buttons("Passes", "All Passes", GOLD, { { "On", "Lime", { Do = "Passes", Value = 1 } }, { "Off", "Red", { Do = "Passes", Value = 0 } } })
	local sure = 0
	buttons("StartOver", "Start Over", { hex("#FF7A8A"), hex("#C4102E") }, { { "Delete My Save", "Red", function()
		if os.clock() < sure then
			send({ Do = "StartOver" })
		else
			sure = os.clock() + 4
			state.Toast("Error", { Text = "Press again to delete your whole save" })
		end
	end } })

	local function refresh()
		for n, l in shows do
			l.Text = n.Now(state.Profile)
		end
	end
	Kit.watch(bag, nil, { "Stardust", "WingPower", "EffectiveLuck", "BestZone", "WingTier", "Workshop" }, refresh)
	bag.add(state.Signals.HubActionResult:Connect(function(action, ok)
		if action == "Admin" and ok then
			state.Toast("Reward", { Text = "Done!" })
			task.delay(0.1, refresh)
		end
	end))
	refresh()
	fitCanvas()
	return bag.clear
end

return AdminScreen
