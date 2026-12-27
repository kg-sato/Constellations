--!nocheck
-- UIText (S5, Wave 1): shared player-facing wording for the HUD, toasts and the reveal summary.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config")
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local Players = game:GetService("Players")
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))

local UIText = {}

-- 1 -> "x1", 1.5 -> "x1.5", 1.25 -> "x1.25"
function UIText.mult(v)
	v = tonumber(v) or 1
	local s = string.format("%.2f", v)
	s = string.gsub(s, "0+$", "")
	s = string.gsub(s, "%.$", "")
	return "x" .. s
end

-- luck: 1.5 -> "x1.5", 24.6 -> "x24", 1234 -> "x1.2K"
function UIText.luck(v)
	v = tonumber(v) or 1
	return if v < 10 then UIText.mult(v) else "x" .. UITheme.fmtShort(math.floor(v))
end

local ORDER = { "Pedestals", "GuaranteedRarityMin", "UnlockAutoDelete", "SpeedPct", "MultiPetTier", "LuckAdd", "PotionMinutes", "Trail" }

-- ZonesConfig.Breakthrough-shaped reward table -> a list of { Key, Text = "+5% Speed", Big = "+5%", Small = "Speed" }
function UIText.breakthroughParts(reward)
	local parts = {}
	for _, k in ORDER do
		local v = if type(reward) == "table" then reward[k] else nil
		if v ~= nil and v ~= false then
			local big, small, text = nil, nil, nil
			if k == "Pedestals" then
				big, small = "+" .. v, if v == 1 then "Pen Space" else "Pen Spaces"
			elseif k == "GuaranteedRarityMin" then
				big, small, text = tostring(v) .. "+", "Next Pet", "Next pet " .. tostring(v) .. "+"
			elseif k == "UnlockAutoDelete" then
				big, small, text = "Auto-Delete", "Unlocked", "Auto-Delete unlocked"
			elseif k == "SpeedPct" then
				big, small = string.format("+%d%%", v), "Speed"
			elseif k == "MultiPetTier" then
				big, small, text = tostring(v) .. " Pets", "Every Landing", "Save " .. tostring(v) .. " pets every landing"
			elseif k == "LuckAdd" then
				big, small = "+1x", "Luck" -- LuckMath.MilestoneX
			elseif k == "PotionMinutes" then
				big, small = "2x Luck", v .. " min"
			elseif k == "Trail" then
				big, small = tostring(v), "Trail"
			end
			if big then
				table.insert(parts, { Key = k, Text = text or (big .. " " .. small), Big = big, Small = small })
			end
		end
	end
	return parts
end

-- the same as one line: "+1 Pen Space, +5% Speed" ("" when empty)
function UIText.breakthrough(reward)
	local words = {}
	for _, p in UIText.breakthroughParts(reward) do
		table.insert(words, p.Text)
	end
	return table.concat(words, ", ")
end

-- failure text from a HubActionResult info / Notify data table
function UIText.reason(info)
	if type(info) ~= "table" then
		return nil
	end
	local r = info.Text or info.Message or info.reason or info.Reason
	if type(r) ~= "string" or r == "" then
		return nil
	end
	if r == "Bad request" then
		return "That didn't work. Try again!"
	end
	-- "Not enough" with a price says how much is missing
	local attr = if r == "Not enough money" then "Stardust" elseif r == "Not enough Wing Power" then "WingPower" else nil
	local missing = if attr and tonumber(info.Cost) then info.Cost - (tonumber(Players.LocalPlayer:GetAttribute(attr)) or 0) else 0
	if missing > 0 then
		return if attr == "Stardust" then "You need $" .. UITheme.fmtShort(missing) .. " more" else "Train for " .. UITheme.fmtShort(missing) .. " more Wing Power"
	end
	return r
end

function UIText.zoneName(zoneId)
	local z = ZonesConfig.Get(tonumber(zoneId) or 0)
	return if z then z.ShortName else "THE SKY"
end

-- "#RRGGBB" for RichText font tags
function UIText.hex(c)
	return string.format("#%02X%02X%02X", math.floor(c.R * 255 + 0.5), math.floor(c.G * 255 + 0.5), math.floor(c.B * 255 + 0.5))
end

return UIText
