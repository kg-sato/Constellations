--!nocheck
-- Cine/WorkshopBeat (2026-12-21, docs/FILM_PLAN.md row 7): a Workshop upgrade bought at the player's own station plays as a
-- film there. This module decides whether, and which one; Cine/WorkshopFilm is the film and Cine/FlightFilm runs it.
--   A stat's first level, and a buy that makes the Workshop grow to its next look (Halfway, Maxed), play whole, 8.5 to 9 s.
--   Every other level plays the short cut, 2.6 s. A tap skips from 1 s on. Reduced Motion gets the same story in still shots.
--   In Studio (tools/workshop_film.py) the attribute QACineFresh plays every buy whole, as in Cinematics, and QAWorkshopFilm =
--   the film's arguments as JSON ({"Stat":"Glide","Level":6,"Look":1,"Grow":2}) plays that film without a buy.
-- UI/WorkshopScreen asks: Allowed(stat) at the press and at the server's answer, Hold(true) at the press, Play once its
-- panel has slid aside. Play closes the window and opens it again after the film with args.Return, so that it plays the new
-- pip; false = no film, the window plays the buy itself. Cinematics installs it, and its own scenes wait while
-- State.CineBusy names this one.
-- TrainingClient (2026-12-22, the Wind Tunnel) buys at its gates, without the window: Film(stat, level, from, done) is the film
-- alone, from = the look the pen still shows, done(why) comes once at its end; nil = it did not start.
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = ReplicatedStorage:WaitForChild("Config")
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local Client = script.Parent.Parent
local UI = Client:WaitForChild("UI")
local Kit = require(UI:WaitForChild("ScreenKit"))
local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))

local WorkshopBeat = {}

local lp = Players.LocalPlayer
local film = nil -- Cine/WorkshopFilm

local function look(levels) -- the number of WorldConfig.Train.Stages the pen shows at these levels
	return WorkshopConfig.Stage(levels, tonumber(lp:GetAttribute("EquippedWingTier")) or 1, WorldConfig.Train.Stages)
end

-- may this buy play here? The player stands at their own station in the hub (on its spot or at its pad) and no scene runs
function WorkshopBeat.Allowed(stat)
	local st = Kit.State()
	if not (film and st) or table.find(WorkshopConfig.Stats, stat) == nil or st.FlightState ~= "Hub" or st.CineBusy or FlightFilm.Now() then
		return false
	end
	local auto = lp:GetAttribute("AutoTest")
	if (type(auto) == "string" and auto ~= "") or lp:GetAttribute("Training") == true then
		return false
	end
	local plot = tonumber(lp:GetAttribute("AssignedPlotIndex")) or 0
	local root = lp.Character and lp.Character:FindFirstChild("HumanoidRootPart")
	return WorldConfig.Plots[plot] ~= nil and root ~= nil and WorldConfig.AtTrainStation(plot, root.Position)
end

-- from the UPGRADE press to the film's end the toasts wait (the server's "level n!" arrives before its answer) and the pen
-- keeps the look it has (TrainingClient): the film shows it grow. Only this hold is let go here, never another's.
local holding = false
function WorkshopBeat.Hold(on)
	on = on == true
	if holding == on then
		return
	end
	holding = on
	local st = Kit.State()
	if st then
		st.WorkshopHold = if on then true else nil
	end
	local ok, toasts = pcall(require, UI:WaitForChild("Toasts"))
	if ok and toasts.SetHeld then
		toasts.SetHeld(on, "Workshop")
	end
end

-- loads what the next film shows: the window calls it as it opens
function WorkshopBeat.Prepare()
	if film then
		film.Load(look(WorkshopConfig.Levels(lp:GetAttribute("Workshop"))))
	end
end

function WorkshopBeat.Film(stat, level, from, done)
	local levels = WorkshopConfig.Levels(lp:GetAttribute("Workshop"))
	levels[stat] = math.max(levels[stat], level)
	local now = look(levels)
	local fresh = RunService:IsStudio() and lp:GetAttribute("QACineFresh") == true
	local running = nil
	running = FlightFilm.Run("WorkshopFilm", {
		Stat = stat, Level = level, Look = from, Grow = if now > from then now else nil, Short = level > 1 and not fresh,
		Plot = tonumber(lp:GetAttribute("AssignedPlotIndex")),
		Done = function(why)
			if running then -- else it failed as it started, and who asked for it goes on without
				WorkshopBeat.Hold(false)
				done(why)
			end
		end,
	})
	if running then
		WorkshopBeat.Hold(true)
	end
	return running
end

function WorkshopBeat.Play(stat, level, train)
	if not WorkshopBeat.Allowed(stat) then
		return false
	end
	local st, SM = Kit.State(), require(UI:WaitForChild("ScreenManager"))
	local window = SM.Current()
	local before = WorkshopConfig.Levels(lp:GetAttribute("Workshop"))
	before[stat] = level - 1
	if not WorkshopBeat.Film(stat, level, look(before), function(why)
		if window and why ~= "Died" and why ~= "Replaced" and st.FlightState == "Hub" then
			task.defer(SM.Open, window, { Train = train == true, Return = { Stat = stat, Level = level } })
		end
	end) then
		return false
	end
	SM.Close(true)
	return true
end

function WorkshopBeat.Install()
	film = film or FlightFilm.Load("WorkshopFilm")
	if RunService:IsStudio() then
		lp:GetAttributeChangedSignal("QAWorkshopFilm"):Connect(function()
			local ok, args = pcall(HttpService.JSONDecode, HttpService, lp:GetAttribute("QAWorkshopFilm"))
			if ok and type(args) == "table" then
				args.Plot = tonumber(lp:GetAttribute("AssignedPlotIndex"))
				FlightFilm.Run("WorkshopFilm", args)
			end
		end)
	end
end

return WorkshopBeat
