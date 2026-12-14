--!nocheck
-- UIText (S5, Wave 1): shared player-facing wording for the HUD, toasts and the reveal summary.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config")
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))

local UIText = {}

-- 1 -> "x1", 1.5 -> "x1.5", 1.25 -> "x1.25"
function UIText.mult(v)
	v = tonumber(v) or 1
	local s = string.format("%.2f", v)
	s = string.gsub(s, "0+$", "")
	s = string.gsub(s, "%.$", "")
	return "x" .. s
end

-- additive luck 0.25 -> "+25% Luck"
function UIText.luckAdd(v)
	return string.format("+%d%% Luck", math.floor((tonumber(v) or 0) * 100 + 0.5))
end

local ORDER = { "Pedestals", "OverdrivePct", "GuaranteedRarityMin", "UnlockAutoDelete", "SpeedPct", "MultiPetTier", "LuckAdd", "Trail" }

-- ZonesConfig.Breakthrough-shaped reward table -> "+1 Pen Space, +25% Overdrive" ("" when empty)
function UIText.breakthrough(reward)
	if type(reward) ~= "table" then
		return ""
	end
	local parts = {}
	for _, k in ORDER do
		local v = reward[k]
		if v ~= nil and v ~= false then
			if k == "Pedestals" then
				table.insert(parts, string.format("+%d Pen Space%s", v, if v == 1 then "" else "s"))
			elseif k == "OverdrivePct" then
				table.insert(parts, string.format("+%d%% Overdrive", v))
			elseif k == "GuaranteedRarityMin" then
				table.insert(parts, "Next drop " .. tostring(v) .. "+")
			elseif k == "UnlockAutoDelete" then
				table.insert(parts, "Auto-Delete unlocked")
			elseif k == "SpeedPct" then
				table.insert(parts, string.format("+%d%% Speed", v))
			elseif k == "MultiPetTier" then
				table.insert(parts, "Multi-Pet Tier " .. tostring(v))
			elseif k == "LuckAdd" then
				table.insert(parts, UIText.luckAdd(v))
			elseif k == "Trail" then
				table.insert(parts, tostring(v) .. " Trail")
			end
		end
	end
	return table.concat(parts, ", ")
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
