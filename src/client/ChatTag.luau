--!strict
-- ChatTag (2026-12-25): the gold [VIP] before a VIP pass owner's name in the chat, as the pass promises (ShopConfig.Passes).
-- The server sets the player attribute VIP (MonetizationServer.applyPasses).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextChatService = game:GetService("TextChatService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any

local ChatTag = {}

function ChatTag.Init()
	local tag = `<font color="#{UITheme.Colors.Gold:ToHex()}">[VIP]</font> `
	TextChatService.OnIncomingMessage = function(message: TextChatMessage): TextChatMessageProperties?
		local source = message.TextSource -- nil for the game's own messages
		local sender = if source then Players:GetPlayerByUserId(source.UserId) else nil
		if not sender or sender:GetAttribute("VIP") ~= true then
			return nil
		end
		local props = Instance.new("TextChatMessageProperties")
		props.PrefixText = tag .. message.PrefixText
		return props
	end
end

return ChatTag
