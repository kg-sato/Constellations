--!strict
-- ChatTag: what stands before a name in the chat: the best section he has landed in (owner, 2027-01-02: "chat tag for your best section"), one short word
-- in that section's colour, and the gold [VIP] of the VIP pass, as the pass promises (ShopConfig.Passes).
-- The server sets both attributes, BestZone (ProfileManager) and VIP (MonetizationServer.applyPasses); what a client writes on itself nobody else sees.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextChatService = game:GetService("TextChatService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any
local ZonesConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("ZonesConfig") :: ModuleScript) :: any

local ChatTag = {}

local SECTIONS = { "Breeze", "Rainbow", "Thunder", "Starlight", "Lunar", "Zodiac", "Mars", "Saturn", "Cyber", "Horizon", "Olympus", "Astral", "Chrono",
	"World Tree", "Starsea", "First Light" } -- [section] = its name in a word, for a phone's narrow chat

local function tag(word: string, colour: Color3): string
	return `<font color="#{colour:ToHex()}">[{word}]</font> `
end

-- the tags of a player, "" for one without any
function ChatTag.Of(player: Player): string
	local best = player:GetAttribute("BestZone")
	local word = SECTIONS[best]
	return (if word then tag(word, ZonesConfig.List[best].Colors.Accent) else "") .. (if player:GetAttribute("VIP") == true then tag("VIP", UITheme.Colors.Gold) else "")
end

function ChatTag.Init()
	TextChatService.OnIncomingMessage = function(message: TextChatMessage): TextChatMessageProperties?
		local source = message.TextSource -- nil for the game's own messages
		local sender = if source then Players:GetPlayerByUserId(source.UserId) else nil
		local tags = if sender then ChatTag.Of(sender) else ""
		if tags == "" then
			return nil
		end
		local props = Instance.new("TextChatMessageProperties")
		props.PrefixText = tags .. message.PrefixText
		return props
	end
end

return ChatTag
