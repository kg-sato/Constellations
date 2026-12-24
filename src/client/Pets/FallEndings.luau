--!strict
-- FallEndings (2026-12-23, owner: "Some of our animations / cutscenes are repetitive / isnt different enough"): what comes after the fight of
-- the fall film: how he and the three clouds that hold his pets come down. They take turns, never the same twice running.
--   1 Backwards         FallFilm's own: on his back, reaching up for what he lost; the burning pile; the first landing of all gets it
--   2 Head first        he dives after the clouds, one hand on the first; wings out as a brake, over the plain like a flat stone
--   3 The falling star  from a quiet meadow: a star falls, swells, breaks into four; a hand comes over the crater's edge
-- The stories: docs/FILM_VARIETY.md section 1. At the end he, the crater and the clouds are where FallFilm's own `after` leaves them, and the
-- last picture is the pick's (site.Pick, site.PickAim, site.Fov).
--   Pick(landing) -> number
--   Add(K, G, which, quick) -> slow     lays its beats: 10 to 12 s, quick 5.6 to 6.6 s; slow = Film's list of slow moments, or nil.
--                                       K = FallFilm's helpers, G = those of its fall and its plain
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local M = {}

local COUNT = 1 -- how many of them are built
local rng = Random.new()
local before = 0
function M.Pick(landing: number): number
	local force = if RunService:IsStudio() then tonumber(Players.LocalPlayer:GetAttribute("QAFallEnding")) else nil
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

function M.Add(K: any, G: any, which: number, quick: boolean): { any }?
	return nil
end

return M
