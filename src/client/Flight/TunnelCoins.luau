--!strict
-- TunnelCoins (owner, 2027-01-01: "have something so that newer sections / higher levels of the trainer give better rewards like the treadmill and
-- trainers in other games"): how the coins of a wind look, so that he sees what it pays. Every second wind has a new kind, from copper to the stars,
-- and the one after it is the same kind, bigger and in a brighter light. The pictures: tools/art/train_coins.py.
--   TunnelCoins.Of(wind) -> Coin       wind = WorkshopConfig.WindOf's number
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local UIAssetIds = require(Shared:WaitForChild("UI"):WaitForChild("UIAssetIds") :: ModuleScript) :: any

export type Coin = { Skin: string?, Icon: string, Light: Color3, Size: number, Glow: number } -- Skin: nil = the model's own; Glow: 0 .. 1, how clear its light is

local TunnelCoins = {}

local LIGHT = { Color3.fromRGB(255, 142, 74), Color3.fromRGB(206, 226, 255), Color3.fromRGB(255, 186, 30), Color3.fromRGB(70, 255, 132), Color3.fromRGB(255, 74, 92), Color3.fromRGB(196, 104, 255),
	Color3.fromRGB(80, 222, 255), Color3.fromRGB(255, 110, 210) }

function TunnelCoins.Of(wind: number): Coin
	local kind, rich = math.clamp((wind + 1) // 2, 1, #LIGHT), wind % 2 == 0
	local own = kind == 3 -- the golden one is the model as it was made
	return { Skin = if own then nil else UIAssetIds["train_coin_" .. kind], Icon = if own then "icon_train_coin" else "icon_train_coin_" .. kind, Light = LIGHT[kind], Size = if rich then 1.14 else 1, Glow = if rich then 0.72 else 0.48 }
end

return TunnelCoins
