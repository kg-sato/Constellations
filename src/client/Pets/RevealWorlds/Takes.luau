--!strict
-- Takes (owner, 2026-12-22: "Add some variation for the reveal / fight scene as the player progresses"): which version of its
-- film a pet gets. The world stays its tier's own, so the tier is known at a glance; what changes from pet to pet is
--   Exit   how it comes out, in the four common tiers: the world's own way, or one that suits the animal (Exits.luau)
--   End    what the player and the pet do with each other while the number climbs, stops and lands, and from which side (ENDS)
--   Place  the section the player has flown in: its sky and its landmarks on the horizon (PLACES)
--   N      one more every film: whatever else has two versions takes turns by it (env.Either, the ramp's knocks)
-- The same exit or ending never comes twice in a row, and some endings wait until the player has flown further (From).
--   For(env, want?) -> Take     want = { N, Exit, End, Zone, Way, Hush, Last }: the landing's section, and what the QA seam asks for
--   Exits(env) -> { string }    the ways out this pet can take
--   Dress(Kit, env, o)          puts the ending into a world's options (Kit.Plan's Film calls it)
--   Step(env, dt)               every frame after the world's own Step: who has left his place for the other
--   Far(env), Sky(env, own), Light(env, own), Tone(env, own)     the place, for the four common worlds
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig") :: ModuleScript) :: any

local M = {}
local V = Vector3.new
local RGB = Color3.fromRGB

-- the sections: their skies (hours of the day where there are two), the colour of the air, and what stands on the horizon:
-- asset, x, y (its middle), z, yaw, times its size. The first two stand behind the pet in the pictures of the two; the third hangs high
-- in the one gap of the wide pictures, so the place is known there too
local ISLE = "RevealWorlds/Stage/IsleC" -- the sky section's tiered isle, built in the garden's style (owner, 2026-12-23: "make sure its fully refined aswell.")
local PLACES: { any } = {
	{ Skies = { "Morning", "Gold" }, Air = RGB(190, 220, 255), Far = { { ISLE, -270, 44, -560, 24, 1.15 }, { ISLE, 190, 96, -640, -40, 0.85 }, { ISLE, 330, 200, -560, 40, 1.1 } } },
	{ Skies = { "Candy" }, Air = RGB(255, 206, 236), Far = { { "CrystalPagoda", -270, 40, -540, 20, 3.2 }, { "RainbowArch", 70, 20, -640, 0, 1.5 }, { "CrystalPagoda", 330, 190, -560, -30, 4.6 } } },
	{ Skies = { "Thunder" }, Air = RGB(120, 160, 236), Far = { { "StormCitadel", -260, 50, -540, 20, 3.6 }, { "StormIsle", 190, 70, -600, -30, 2.8 }, { "StormAnvil", 330, 205, -560, 10, 6 } } },
	{ Skies = { "Orbit" }, Air = RGB(120, 140, 220), Far = { { "FacetedPlanet", -280, 100, -560, 20, 4.4 }, { "OrbitBeacon", 180, 90, -540, 0, 4.4 }, { "StationModule", 330, 205, -560, -30, 5.6 } } },
	{ Skies = { "Moon" }, Air = RGB(150, 164, 224), Far = { { "MoonTempleArch", -250, 30, -540, 20, 3.4 }, { "LunarAsteroid", 170, 110, -540, 30, 4 }, { "LunarAsteroid", 330, 205, -560, 80, 7 } } },
	{ Skies = { "Nebula" }, Air = RGB(196, 140, 236), Far = { { "ArmillaryRing", 40, 90, -640, 0, 1 }, { "GalaxyMonolith", -260, 40, -540, 20, 2.4 }, { "SkyTemple", 330, 200, -560, -30, 2.3 } } },
	{ Skies = { "Mars" }, Air = RGB(255, 150, 104), Far = { { "VolcanoMega", -270, 40, -560, 20, 2.8 }, { "MagmaIsle", 190, 90, -560, -30, 3 }, { "MagmaIsle", 330, 205, -560, 40, 4.4 } } },
	{ Skies = { "Rings" }, Air = RGB(168, 212, 255), Far = { { "SaturnGiant", -280, 120, -580, 16, 4.6 }, { "FrostIsle", 190, 50, -540, -30, 3 }, { "FrozenComet", 330, 215, -560, -60, 7 } } },
	{ Skies = { "Neon" }, Air = RGB(168, 120, 236), Far = { { "Mothership", -250, 130, -580, 0, 3 }, { "UfoSaucer", 180, 100, -520, -20, 4.4 }, { "BeamRing", 330, 205, -560, 20, 3.4 } } },
	{ Skies = { "Rim" }, Air = RGB(150, 104, 196), Far = { { "BlackHoleMega", -260, 120, -580, 0, 4 }, { "LensRing", 190, 80, -560, 25, 2.6 }, { "WreckShard", 330, 205, -560, 30, 4.4 } } },
	{ Skies = { "Olympus", "Gold" }, Air = RGB(255, 232, 190), Far = { { "OlympusPeak", -270, 40, -580, 25, 2 }, { "TempleIsle", 180, 90, -560, -30, 2.6 }, { "TempleIsle", 330, 205, -560, -40, 3.4 } } },
	{ Skies = { "Pantheon" }, Air = RGB(120, 206, 204), Far = { { "PantheonDome", -260, 60, -580, 0, 2.8 }, { "SignRing", 190, 90, -560, -25, 2.8 }, { "SignRing", 330, 205, -560, 25, 3.6 } } },
}

-- the endings, in beats: Hero = the first picture of the two, Count = the number sets off, Race = it still climbs (a rare pet's
-- takes long: he goes from one act to the other), Stop = it seems to have stopped, Land = it lands, Then = some seconds after that. A beat = { his act (Flight/BodyPose), Pet = the pet's answer, Mark = marks at
-- his head, PetMark = at the pet's }. Near = how far from the pet's side he waits, studs (else at his mark); Land.Near = he runs
-- up to it; Land.Leap = it jumps at him (no pet that would fill the picture: Small). Low = the act for a pet he has to kneel to.
-- Up = the two of them look up at the number until it lands. Side -1 = the lens goes round them the other way, and comes down from
-- higher up (never to his left: there his wings stand before him)
local ENDS: { any } = {
	{ Name = "joy", Hero = { "handsToCheeks", Pet = "perk" }, Count = { "leanCurious", Up = true }, Race = { "handsOnHead", Up = true }, Stop = { "mouthCovered", Mark = "sweat" }, Land = { "jumpForJoy", Pet = "hop", PetMark = "hearts" } },
	{ Name = "hug", Near = 2, Side = -1, Hero = { "adoreIt", Pet = "perk" }, Count = { "reachToPet", Pet = "nuzzle" }, Race = { "pointAtIt", Up = true }, Land = { "hugPet", Low = "hugSmall", Near = 0.8, Pet = "nuzzle", PetMark = "hearts" } },
	{ Name = "bowled", Near = 1.8, Small = true, Hero = { "leanCurious", Pet = "perk" }, Count = { "reachToPet", Pet = "lean" }, Race = { "pointAtIt", Up = true }, Land = { "bowledOver", Leap = true, Pet = "hop", Mark = "stars" } },
	{ Name = "relief", Side = -1, Hero = { "handsOnHead", Pet = "perk" }, Count = { "peekFingers", Up = true }, Race = { "handsOnHead", Up = true }, Stop = { nil, Mark = "sweat" }, Land = { "kneesGiveWay", Pet = "hop" }, Then = { "wipeEyes", After = 1.6, Pet = "nuzzle", PetMark = "hearts" } },
	{ Name = "cheer", From = 2, Hero = { "pointAtIt", Pet = "hop" }, Count = { "handsOnHead", Up = true }, Race = { "pointAtIt", Up = true, Pet = "perk" }, Stop = { "mouthCovered", Mark = "sweat" }, Land = { "fistPull", Pet = "trick" } },
	{ Name = "belly", From = 3, Near = 2.6, Side = -1, Hero = { "startleJump", Pet = "hop", Mark = "shock" }, Count = { "leanCurious", Pet = "lean", Up = true }, Race = { "handsToCheeks", Up = true }, Land = { "bellyLaugh", Pet = "trick" } },
	{ Name = "clap", From = 4, Near = 2.6, Hero = { "mouthCovered", Pet = "perk" }, Count = { "adoreIt" }, Race = { "pointAtIt", Up = true, Pet = "perk" }, Land = { "clapping", Pet = "hop", PetMark = "hearts" } },
	{ Name = "shy", From = 5, Side = -1, Hero = { "peekFingers", Pet = "perk" }, Count = { "handsToCheeks", Up = true }, Race = { "backAway", Up = true }, Stop = { "peekFingers", Mark = "sweat" }, Land = { "jumpForJoy", Pet = "trick" } },
}

-- animals that dig; the flyers and the big ones are told by PetsConfig
local DIGS = { StaticHedgehog = true, DustArmadillo = true, CoilSnail = true, CloverLadybug = true, StarHamster = true, WindBunny = true, MoonRabbit = true, PrismFox = true, SparkWolf = true, CinderSalamander = true, MagmaHound = true, MechaDog = true }

function M.Exits(env: any): { string }
	local id = env.SpeciesId
	if env.Tier > 4 then
		return { "own" }
	elseif DIGS[id] then
		return { "dig", "peek", "own", "break" }
	elseif PetsConfig.Get(id) and PetsConfig.Get(id).Flying then
		return { "burst", "own", "peek" }
	elseif (PetsConfig.Footprint[id] or 4) >= 6 then
		return { "break", "own", "burst" }
	end
	return { "peek", "own", "break", "burst" }
end

local turn: { [string]: number } = {} -- N of each rarity
local last: { Exit: string?, End: string? } = {} -- what the last film showed

function M.For(env: any, want: any?): any
	local q = want or {}
	local best = tonumber(Players.LocalPlayer:GetAttribute("BestZone")) or 0
	local def = PetsConfig.Get(env.SpeciesId)
	local n = tonumber(q.N) or (turn[env.Rarity] or math.random(0, 23)) + 1
	turn[env.Rarity] = n
	-- the next one of the list that was not shown last
	local function pick(list: { any }, k: number, was: any): any
		local one = list[k % #list + 1]
		return if one == was and #list > 1 then list[(k + 1) % #list + 1] else one
	end
	local exit = q.Exit or pick(M.Exits(env), n, last.Exit)
	local ends = {}
	for _, e in ENDS do
		if e.Name == q.End then
			ends = { e }
			break
		elseif best >= (e.From or 0) and not (e.Small and env.PetSize.Y > 6.5) then
			table.insert(ends, e)
		end
	end
	local ending = pick(ends, n + n // #ends, last.End) -- (a step on every round: the same two do not always meet)
	last.Exit, last.End = exit, ending
	local zone = math.clamp(math.floor(tonumber(q.Zone) or (def and def.Section) or best), 1, #PLACES)
	local place = PLACES[zone]
	return { N = n, Exit = exit, End = ending, Zone = zone, Place = place, Way = q.Way, Hush = q.Hush, Last = q.Last,
		Sky = if env.Tier == 1 or n % 2 == 1 then place.Skies[(n // 2) % #place.Skies + 1] else nil } -- a Common's sky is always the section's, the others' every second time
end

-- the place ------------------------------------------------------------------------------------------------------------------

-- the section's landmarks, behind the storm until it opens
function M.Far(env: any)
	for i, c in env.Take.Place.Far do
		if not (env.Phone and i == 2) then
			env.Prop(c[1], CFrame.new(c[2], c[3], c[4]) * CFrame.Angles(0, math.rad(c[5]), 0), c[6])
		end
	end
	if env.Take.Sky then
		env.Set.Preload({ env.Take.Sky })
	end
end
function M.Sky(env: any, own: string): string
	return env.Take.Sky or own
end
-- a colour of the world's own far things, in the section's air
function M.Tone(env: any, own: Color3): Color3
	return if env.Take.Sky then own:Lerp(env.Take.Place.Air, 0.45) else own
end
function M.Light(env: any, own: { [string]: any }): { [string]: any }
	if not env.Take.Sky then
		return own
	end
	local air, v = env.Take.Place.Air, table.clone(own)
	v.AtmosphereColor, v.AtmosphereDecay = air, air:Lerp(Color3.new(), 0.3)
	v.Ambient, v.OutdoorAmbient = v.Ambient:Lerp(air, 0.16), v.OutdoorAmbient:Lerp(air, 0.24)
	return v
end

-- the ending -----------------------------------------------------------------------------------------------------------------

-- `near` studs beside the pet. At arm's length he stands right by it, else a step behind it with his chest half to the lens, as an
-- actor does: his face shows, and both hands
local function spot(env: any, near: number): CFrame
	local s, p = env.PetSize, env.Marks.Pet
	local by = near < 1.4
	local at = p + V(-0.5 * math.max(s.X, s.Z) - near, 0, if by then 0 else -1.2)
	return CFrame.lookAt(at, at + V(1, 0, if by then 0.3 else 0.7))
end

function M.Dress(Kit: any, env: any, o: any)
	local take = env.Take
	local e = take.End
	local A = env.Marks.Avatar
	local function eyes(): Vector3
		local at = if take.Spot then take.Spot.Position else A
		return at + V(0, env.Avatar.Height * 0.86, 0)
	end
	local function crown(): Vector3 -- over the pet's head
		return env.At((take.PetAt or env.Marks.Pet) + V(0, env.PetSize.Y * 0.8, 0.3))
	end
	local function each() -- they look at each other
		env.PetLook(eyes())
		env.Gaze(function(): Vector3
			return (take.PetAt or env.Marks.Pet) + V(0, env.PetSize.Y * 0.6, 0)
		end)
	end
	local function play(b: any)
		if not b then
			return
		end
		if b.Up then
			local number = env.Marks.Pet + V(0.5 * env.PetSize.X + 5, 4.5, 3) -- where it stands in the picture
			env.PetLook(number)
			env.Gaze(number)
		elseif b == e.Hero or b == e.Land then
			each()
		end
		if b[1] then
			Kit.Act(env, if b.Low and env.PetSize.Y < 4.6 then b.Low else b[1], 0.25)
		end
		if b.Near then
			take.Run = { t = 0, secs = 0.32, from = take.Spot or CFrame.lookAt(A, env.Marks.Pet), to = spot(env, b.Near) }
		end
		if b.Near or b.Leap then
			take.Turn, take.Leap = 0, b.Leap
		end
		if b.Pet == "trick" then
			env.PetTrick()
		elseif b.Pet then
			env.PetPose(b.Pet, 1.4)
		end
		if b.Mark then
			env.Mark(b.Mark)
		end
		if b.PetMark then
			env.Mark(b.PetMark, crown)
		end
	end
	local told: { [string]: boolean } = {}
	env.OnBeat = function(beat: string)
		if told[beat] then
			return
		end
		told[beat] = true
		play(e[beat])
		if beat == "Count" and env.Tier > 4 then
			for i = 1, 3 do
				env.After(1.45 * i, function()
					if not told.Stop and not told.Land then
						play(if i % 2 == 1 then e.Race else e.Count)
					end
				end)
			end
		elseif beat == "Land" and e.Then then
			env.After(e.Then.After, function()
				play(e.Then)
			end)
		end
	end
	table.insert(o.Cues, { "hero", 0, Do = function()
		take.Spot = if e.Near or env.Tier <= 6 then spot(env, e.Near or 2.9) else CFrame.lookAt(A, A + V(1, 0, 0.7))
		play(e.Hero)
	end })
	if e.Side == -1 and env.Tier <= 4 then -- (the higher worlds set the sky behind the pet for the lens they have)
		for _, name in { "hero", "two" } do
			local c = o.Shots[name].Cam
			c[1], c[2] = c[2] + V(0, 2.2, 0), c[1]
		end
	end
end

function M.Step(env: any, dt: number)
	local take = env.Take
	local run = take.Run
	if run then
		run.t = math.min(1, run.t + dt / run.secs)
		take.Spot = run.from:Lerp(run.to, run.t * run.t * (3 - 2 * run.t))
	end
	if take.Spot then
		env.AvatarAt(take.Spot)
	end
	if take.Turn then -- it turns to him, or crouches for a tenth of a second and is in his arms
		take.Turn = math.min(1, take.Turn + dt / 0.42)
		local u = math.clamp((take.Turn - 0.24) / 0.76, 0, 1)
		take.PetAt = env.Marks.Pet + (if take.Leap then V(-1.5 * u, 6.8 * u * (1 - u), 0.3 * u) else Vector3.zero)
		env.PetAt(CFrame.lookAt(take.PetAt, take.PetAt + V(-math.sin(0.8 * u), 0, math.cos(0.8 * u))))
	end
end

return M
