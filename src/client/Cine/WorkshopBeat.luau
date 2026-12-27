--!nocheck
-- Cine/WorkshopBeat (2026-12-24, owner: "only cutscenes for when all 3 are upgraded by 1 level in the training"): the film in the
-- middle of a training visit, once the lowest of the three levels has gone up. TrainingClient (the Wind Tunnel) asks for it;
-- Cine/WorkshopFilm is the film and Cine/FlightFilm runs it.
--   Film(levels, from, done)   levels = the player's own now, from = the look the pen still shows: a bigger one that they have earned
--                              grows in the film. done(why) comes once at its end; nil = it did not start
--   Hold(on)                   the pen keeps the look it has (Flight/PenStations) until the film has begun, which shows the next one
--   Prepare(levels)            loads what the next film shows
--   Warm(levels, from)         just before Film, waits: draws it once, so that nothing comes up grey
-- In Studio (tools/workshop_film.py) the attribute QAWorkshopFilm = the film's arguments as JSON plays it without a buy:
-- {"Levels":{"WingSize":3,"TopSpeed":3,"Glide":3},"Look":1,"Grow":2}, Grow only for the film of a look that grows.
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = ReplicatedStorage:WaitForChild("Config")
local WorkshopConfig = require(Config:WaitForChild("WorkshopConfig"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local Kit = require(script.Parent.Parent:WaitForChild("UI"):WaitForChild("ScreenKit"))
local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))

local WorkshopBeat = {}

local lp = Players.LocalPlayer
local film = nil -- Cine/WorkshopFilm

local function look(levels) -- the number of WorldConfig.Train.Stages the pen shows at these levels
	return WorkshopConfig.Stage(levels, tonumber(lp:GetAttribute("EquippedWingTier")) or 1, WorldConfig.Train.Stages)
end

function WorkshopBeat.Hold(on)
	local st = Kit.State()
	if st then
		st.WorkshopHold = if on then true else nil
	end
end

function WorkshopBeat.Prepare(levels)
	if film then
		film.Load(look(levels))
	end
end

-- waits a moment: what the film of a look that grows brings is drawn before it begins (the clouds are closed meanwhile)
function WorkshopBeat.Warm(levels, from)
	local now = look(levels)
	if film then
		film.Warm(from, if now > from then now else nil)
	end
end

function WorkshopBeat.Film(levels, from, done)
	local now = look(levels)
	local running = nil
	running = FlightFilm.Run("WorkshopFilm", {
		Levels = levels, Look = from, Grow = if now > from then now else nil,
		Plot = tonumber(lp:GetAttribute("AssignedPlotIndex")),
		Done = function(why)
			if running then -- else it failed as it started, and who asked for it goes on without
				done(why)
			end
		end,
	})
	return running
end

function WorkshopBeat.Install()
	film = film or FlightFilm.Load("WorkshopFilm")
	if RunService:IsStudio() then
		lp:GetAttributeChangedSignal("QAWorkshopFilm"):Connect(function()
			local ok, args = pcall(HttpService.JSONDecode, HttpService, lp:GetAttribute("QAWorkshopFilm"))
			if ok and type(args) == "table" then
				args.Plot = tonumber(lp:GetAttribute("AssignedPlotIndex"))
				local now = FlightFilm.Load("WorkshopFilm") -- film_lab.py puts newer ones in
				if now and now.Warm then
					now.Warm(args.Look, args.Grow)
				end
				FlightFilm.Run("WorkshopFilm", args)
			end
		end)
	end
end

return WorkshopBeat
