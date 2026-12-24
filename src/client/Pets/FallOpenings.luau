--!strict
-- FallOpenings (2026-12-23, owner: "Some of our animations / cutscenes are repetitive / isnt different enough"): what comes before the fight
-- of the fall film: how he is found with his three pets, and how the storm gets them. They take turns, never the same twice running.
--   1 Evening       FallFilm's own: the glide, the eyes behind them; the first landing of all gets it
--   2 The soft bed  he lies down on a small cloud with his pets; it breathes: it is the tip of the giant's nose
--   3 The hunt      in the middle of a chase; the round light he flies for closes, and it was the mouth
-- The stories: docs/FILM_VARIETY.md section 1. At the end the pets are where FallFights begins: closed in the storm's hand (hands[1]); in the
-- quick cut of fight 2 (Breath) they are still round him.
--   Pick(landing) -> number    Light(which, look, full) -> Color3   of its first picture, for the clouds that open the film
--   Add(K, which, quick)       lays its beats: 14 to 16 s, quick 2.9 to 3.6 s. K = FallFilm's helpers
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local M = {}

local COUNT = 1 -- how many of them are built
local rng = Random.new()
local before = 0
function M.Pick(landing: number): number
	local force = if RunService:IsStudio() then tonumber(Players.LocalPlayer:GetAttribute("QAFallOpening")) else nil
	if force then
		return force
	end
	if landing <= 1 or COUNT == 1 then
		before = 1
	else
		local i = rng:NextInteger(1, if before > 0 then COUNT - 1 else COUNT)
		before = if before > 0 and i >= before then i + 1 else i
	end
	return before
end

function M.Light(which: number, look: any, full: boolean): Color3
	return (if full then look.calm else look.pale):Lerp(Color3.new(1, 1, 1), 0.3)
end

function M.Add(K: any, which: number, quick: boolean)
end

return M
