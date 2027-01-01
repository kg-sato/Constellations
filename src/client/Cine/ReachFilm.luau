--!nocheck
-- Cine/ReachFilm (2027-01-01, owner: "The fly farther cutscene needs to be in the same section and not at home as to not make it too dramatic. Make it
-- similar to the new section cutscene"): the training has come to its next level, and his wings carry him into one more section. One short glide, the same
-- for every section and in each one's own look, sky and light: he flies up to its gate, the lens comes round his shoulder, and the land behind it lies
-- before him; its name flies in as it does when he gets there (Cine/HorizonFilm), and under it "You can reach it now!". Then the wind has him again.
--   ReachFilm.Load(zone)                  ahead of time: the pictures of its sky
--   ReachFilm.Ready(zone) -> boolean      behind the clouds: brings its sky and light, and waits, 1.8 s at the most, until the world is lit by them and the section is
--                                         on this device (Systems/SectionAhead). false = it is not, and there is no film
--   ReachFilm.Play({ Zone, Double?, Done? })   through FlightFilm.Run. Double = the FlightDouble that trains (TrainingClient moves its joints and keeps
--                                         it); without one (tools/film_lab.py) it takes its own. A tap skips it
-- The real character stays where it is the whole time.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local FlightDouble = require(script.Parent:WaitForChild("FlightDouble"))
local HorizonFilm = require(script.Parent:WaitForChild("HorizonFilm"))
local Sets = require(script.Parent:WaitForChild("Sets"))
local Client = script.Parent.Parent
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))
local SectionReady = require(Client:WaitForChild("Flight"):WaitForChild("SectionReady"))
local CineUI = require(Client:WaitForChild("UI"):WaitForChild("CineUI"))
local CorridorMath = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("CorridorMath"))
local ZonesConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("ZonesConfig"))

local ReachFilm = {}

local GLIDE, NAME, OFF, LENGTH = 2.5, 1.25, 3.05, 3.5 -- seconds: he is there; the name flies in; the lens goes on through it; the end
local FROM, TO = -140, -26 -- where he flies, studs from the gate
local LIT, WAIT = 0.7, 1.8 -- seconds the engine needs to light the world by a new sky once its pictures are here (until then its haze is the old one's); the longest wait
local THIN = 0.2 -- how dense the haze is until then, in case it takes longer

local function smooth(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end

local function light(n, haze) -- as he will see it from the air
	local air = ZonesConfig.Get(n).Air
	return Sets.Section(n, { AtmosphereDensity = haze or air.AtmosphereDensity, Brightness = air.Brightness }).Light
end
local function dress(n)
	Sets.Look({ Sky = n, Light = light(n, THIN), Haze = ZonesConfig.Get(n).Colors.Fog }, 0)
end

-- the storm clouds of the road before its gate go while the film runs: one of them stood in the lens's way (section 4, 2027-01-01)
local function storms(zone, shown)
	local road = workspace:FindFirstChild("SkyCorridor")
	local all, gate = road and road:FindFirstChild("StormClouds"), CorridorMath.worldPos(zone.StartS, 0, 0)
	for _, m in if all then all:GetChildren() else {} do
		if m:IsA("Model") and (m:GetPivot().Position - gate).Magnitude < 260 then
			for _, d in m:GetDescendants() do
				if d:IsA("BasePart") then
					d.LocalTransparencyModifier = if shown then 0 else 1
				end
			end
		end
	end
end

function ReachFilm.Load(zone)
	if ZonesConfig.Get(zone) then
		FXKit.load(Sets.Pictures(zone))
	end
end

function ReachFilm.Ready(zone)
	local sky, since = nil, os.clock()
	dress(zone)
	task.spawn(function()
		ReachFilm.Load(zone)
		sky = os.clock()
	end)
	while os.clock() - since < WAIT and not (sky and os.clock() - sky > LIT and SectionReady.Is(zone)) do
		task.wait()
	end
	local here = SectionReady.Here(zone)
	if not here then
		Sets.HubLook()
	end
	return here
end

function ReachFilm.Play(o)
	local zone, land = ZonesConfig.Get(o.Zone), HorizonFilm.LANDS[o.Zone]
	local D = zone and land and (o.Double or FlightDouble.Take())
	if not D then
		return nil
	end
	local side = if o.Zone % 2 == 0 then 1 else -1 -- the shoulder the lens comes round, and the edge the name comes from
	local function at(s, x, y)
		return CorridorMath.worldPos(zone.StartS + s, side * x, y)
	end
	local film = nil
	local function him() -- he comes up to the gate and hangs in the air before it
		local u = math.clamp(film.T / GLIDE, 0, 1)
		return FROM + (TO - FROM) * (1 - (1 - u) ^ 2), -9 * smooth(u), 1 + 3 * smooth(u) + 0.5 * math.sin(film.T * 2.4)
	end
	local function eye() -- close behind him, then out to his other side and a little under him: he hangs over the name; it never stands, and at the end goes on into the section
		local s, x, y = him()
		local k, on = smooth(film.T / GLIDE), math.clamp((film.T - OFF) / (LENGTH - OFF), 0, 1) ^ 2
		return at(s - 15 - 12 * k + 2.4 * film.T + 70 * on, x + 5 + 6 * k - 4 * on, y + 2.5 - 5 * k + 0.7 * film.T)
	end
	local function look()
		local k = smooth(film.T / GLIDE)
		return at(40 + 60 * k, -2 + 2 * k, 1 - 11 * k)
	end

	dress(o.Zone)
	storms(zone, false)
	local title = CineUI.ZoneTitle({ Name = zone.ShortName, Say = "You can reach it now!", Paint = land.Paint or zone.Colors.Accent, From = Vector2.new(1.2 * side, 0), In = NAME, Out = OFF })
	local sparks = FlightFilm.Fx("Reach", FXKit.layers(land.Fx()))
	sparks.part.Size = Vector3.new(20, 1, 20)
	D.Cut()
	D.Act("flight", 0.01)
	D.Wings("beat", true)
	D.Face("awe")
	D.Rim(0.2)
	film = FlightFilm.Play({
		Name = "Reach " .. o.Zone,
		Mode = "Default", Hold = true, NoSigns = true, Brief = true, NoStick = true,
		Double = if o.Double then nil else D,
		Skip = LENGTH - 0.25, SkipAfter = 0.4,
		Film = { Length = LENGTH, Shots = { { At = 0, Cam = eye, Look = look, Mm = { 22, 19 }, Roll = { 3 * side, 0 }, Ease = "Out" } }, Cues = {
			{ At = 0.05, Sfx = "WhooshLow", Opts = { Volume = 0.35 } },
			{ At = 0.45, Do = function()
				Sets.Look({ Light = light(o.Zone) }, 0.7)
			end },
			{ At = NAME, Sfx = land.Sfx, Opts = { Volume = 0.35 } },
			{ At = NAME + 0.05, Sfx = "SparkleRise", Opts = { Volume = 0.45 } },
			{ At = NAME + 0.1, Do = function()
				D.Act("yes", 0.25)
				D.Face("laugh")
				FlightFilm.Emit("Reach", D.Root.CFrame * CFrame.Angles(-math.pi / 2, 0, 0), nil, 0.6)
			end },
			{ At = OFF, Sfx = "WhooshFast", Opts = { Volume = 0.4 } },
		} },
		Step = function(f)
			local s, x, y = him()
			local lean = 62 - 48 * smooth((f.T - 0.5) / (GLIDE - 0.7)) -- he lies in the air, and rises as he slows down
			D.Put(FlightDouble.Flyer(at(s, x, y), CorridorMath.DIR, side * 0.18 * math.sin(math.pi * math.clamp(f.T / GLIDE, 0, 1)), lean), f.view and f.view.Position)
			title.At(f.T)
		end,
		Done = function(why)
			title.Destroy()
			sparks.part:Destroy()
			Sets.HubLook()
			storms(zone, true)
			D.Rim(0)
			D.Face("calm")
			if o.Done then
				o.Done(why)
			end
		end,
	})
	if not film then
		title.Destroy()
		sparks.part:Destroy()
		Sets.HubLook()
		storms(zone, true)
	end
	return film
end

return ReachFilm
