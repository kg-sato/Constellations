--!strict
-- RevealFilm (2026-12-21, docs/FILM_PLAN.md film 2 "Break the storm"): the pet reveal, from the picked storm cloud to the
-- pet standing beside the player with its facts shown. This module is the shared part: the plain, the player's double, the
-- knocks that climb through the rarity colours up to the true tier, the hush, the skip, the name / odds / size beats and
-- the way out. The sky that opens for each tier is a world of its own, one module each in Pets/RevealWorlds.
--
-- HOW THE LANDING CALLS IT (WakeReveal, after the pick, in place of its swipes and its card; Cinematics does the same for the pets of a reward):
--   local RevealFilm = require(script.Parent:WaitForChild("RevealFilm"))
--   RevealFilm.Prepare(speciesId, rarity)       -- optional, builds the set early: at the pick without a rarity, then with it
--   local film = RevealFilm.Play({ Pet = rolledPet })
--       Pet    the server's record of the pet (SpeciesId, Rarity, SizeTier, Scale, MutMod ...), the one ShowPet gets; left out =
--              the rarest of All
--       First  true = the whole film, false = the short cut; left out = by the pet's rung in the section it was caught in (data.Zone,
--              PetsConfig.Rung; owner, 2027-01-02): its two rarest rarities the whole film, every time (of a pet that is only sold, his first), the
--              ones between the short film of their world, and its two lowest rarities all one and the same short film, whatever First says:
--              Common's world, where he blows the cloud open, in the colours and under the sky of the section
--              In the whole film a boss (31 December, Cine/BossFilm) comes in an entrance of its own after the knocks, in place of the world's film: that
--              shows its last picture after it. A tap goes to the entrance's last picture, a second one ends it
--       Quick  true = only the settled end of it: the pet, its card and its number (2026-12-25: a pet he knows)
--       Auto   true = nobody looks on (Auto-Launch): the two buttons at the end go on by themselves almost at once
--     The count of the "1 in N" (owner, 2027-01-01: "the final rng number reveal isnt skippable", "longer to build suspense") is the same in every film:
--     LuckMath.CountSeconds (by the rung too) by the clock on the wall. A tap before it goes to its first number, one in it does nothing, one after it goes to the end.
--     Then UI/PenOffer asks: PUT IN PEN, or on. Play returns when he has pressed one
--   film.Skipped = he tapped it away      film.Since = os.clock() at the end of the reveal: the button he pressed
--   film.Leave()                                -- they leave the picture (Pets/GreetWays), while the caller closes its cover over them
--       Zone   the section the player has just flown in: the common tiers' worlds stand there (default: the pet's own)
--       Light  LightingFx.Capture() from before the landing's own light, when it changed the light (default: now)
--       All    every pet that came, Pet too: with two or more of them Pets/AllOfThem follows the film, in the same place
--       Only   true = that scene alone, for pets who come after the film (called back)
--       Open   called when the picture stands, for a caller who plays it behind a closed UI/CloudCover
--     Play yields until the pet stands revealed and its facts have been shown; the last picture keeps living.
--   film.Close()                                -- call it under a full screen cover (the wind wipe): the set, the sky and
--                                               -- the light go back; the caller then sets its own camera
--   RevealFilm.Rarest(pets) -> the one of them whose film it is when Pet is left out
-- The caller leaves the camera, the pose and the lighting alone from Play until Close. The real character is not moved:
-- a double of it acts at the slot (-9000, 3000, 6000).
--
-- STUDIO SEAM (tools/reveal_film.py): LocalPlayer attribute QARevealFilm = JSON { Rarity, SpeciesId, Size?, Short?, Calm?, Phone?,
--   Fast?, N?, Exit?, End?, Zone?, Caught?, Way?, Hush?, Last?, All?, Only? } (Caught: the section it was caught in, its rung goes by that; Fast: the player's faster films; All: the pets that come with it,
--   each { Rarity, SpeciesId?, Size?, Mut?, OneIn? (0 = no number: no count) }; Only: their scene alone; the others: which version of the film, see
--   RevealWorlds/Takes, RevealRamp).
--   Phone = the small budget of a real phone: Studio's device pictures keep the PC's keyboard, so nothing else asks for it.
--
-- A WORLD: src/client/Pets/RevealWorlds/<Rarity>.luau. A tier without one yet plays Mythic's. The shape is stable.
--   return {
--     Length = 16, Short = 7,        scene seconds, whole and short, from the end of the hush to the last picture
--     Settle = 12, SettleShort = 5,  the scene second a skip goes to: the hero picture, pet and player side by side
--     Prepare = function(env)        may yield; builds the world into env.Folder during the knocks (not on screen yet)
--     Film = function(env, short)    returns the Film.new options (Shots, Cues, Slow); Space, Length, Calm, Sfx and Shake
--                                    are filled in here
--     Step = function(env, film, dt) every frame before the camera; dt is scene time, so slow motion slows it. Place things
--                                    from film.T, not from sums, so that a skip lands in the right state
--     Clean = function(env)          whatever is not in env.Folder
--     Lead = function(K) -> seconds  its own quick way in, in place of the knocks and the hush (RevealRamp); such a film is brisk: no slower
--                                    than it is written, its shots as short as they are, the odds counted as fast as in a short film
--     Wait = function(env, film, dt)  every frame of the way in, once Prepare is through
--   }
--   Second 0: the hush has just ended. The plain lies in its storm light, the cloud hovers closed at Marks.Cloud, lit in
--   env.Color, the player stands at Marks.Avatar with the arms up before the face, the pet is hidden.
--   The world then opens the cloud in its own way, brings the pet to Marks.Pet and calls env.Card("Name") and env.Card("Odds")
--   on its own beats. The odds count up in whole numbers (UI/OddsCount), 1.5 s for a Common to 6 s for the rarest; the size
--   (nothing for a Normal one) waits for the number to land, whenever it is called. A fact left out is shown after the film.
--   A world frames the pet at its Normal size (PetSize); when it grows the engine moves back and opens the lens for it (drive).
--   env.OnBeat = function(beat)   told "Name", "Count" (the number sets off), "Stop" (it seems to have stopped), "Land"; "Skip" = a tap went to the settled
--                        picture, right after it is there, and the count is still to come
--   Cues that a skip must not lose (the cloud gone, the pet shown, the sky and the light changed) carry Keep = true.
--
-- env, all positions in SET space (origin = the ground under the cloud, +Z to the camera, -Z to the horizon, +X camera
-- right, y 0 = the ground); Film's own rule stays: a Vector3 in a shot is set space, a function returns a WORLD point.
--   Space, Folder, Calm, Short, Phone (a small budget), Marks = { Cloud, Pet, Avatar } (Vector3)
--   Take = this film's version (RevealWorlds/Takes: no two in a row alike)   Either(a, b) one of two, by turns
--   After(seconds, fn)            once, that many seconds of the film's clock from now; a skip drops it
--   At(v) -> world Vector3        AtCF(cf) -> world CFrame
--   Dist(height, mm, share) -> studs from which something `height` tall fills `share` of the picture's height
--   the pet: Pet = Model, PetSize = Vector3, SpeciesId, Rarity, Tier, Color, Data
--     PetShow(on, model?)  PetAt(cf, model?) its feet and its facing (LookVector), every frame if it flies
--     PetAir(on, model?)   legs in the air, no shadow    PetPose(name, seconds?, model?) stand lean perk hop nuzzle sit
--     PetLook(point?, model?)   PetBlack(on, rim?, model?) the silhouette   PetTrick(model?)
--     PetMove(on, model?)  its signature move and effect (Pets/CreatureMoves), or an end to it; nothing for a pet without one
--     Twin(times, black?) -> Model   a second, living copy at `times` the pet's size, hidden until PetShow (a shadow as
--                          tall as a tower, a spirit); every pet function above takes it as its last argument
--     Giant                true while such a twin is the picture (RevealWorlds/LookUp, from Legendary up): its lens is left alone, its size not told
--   the player: Avatar = { Model, Rig, Root, Height }
--     AvatarAt(cf)         its feet and its facing, every frame if it moves or floats
--     Act(name, seconds?, add?)   a reaction (the list at the top of Flight/BodyPose: jumpForJoy, handsToCheeks, bowledOver ...) or
--                          a pose blended to in `seconds`; add = angles on top
--     Mark(kind, at?)      marks of blocks round the head or at a world point: "shock", "sweat", "hearts", "stars"
--     Gaze(point | fn | nil)      the head and the chest follow a set point (or a function that returns one)
--     Wings("fold" | "open" | "beat", now?)   on its back, spread wide, beating; now = there at
--                          once. Before a cut to the face call it and Act(pose, 0) 0.04 s early: joints move after the picture is
--                          drawn, so a wing still on its way would fill the new shot's first frames
--   the cloud: Cloud.Core() its middle   .Show(color?, bright) .Shape(k) .Knock(dent, shake) .Leak(n, reach, alpha) .Bolts()
--     .Form(0..1) how much of it is there (part of it = its puffs part, and the board in its hollow shows)   .Lift(studs) it rises and swells
--     .Side(way) a blow that throws it to one side (1 or -1)   .At(cf?) holds it at a set CFrame (nil = its place)   .Pop(power 1..3) its puffs fly apart   .Hide() (both in one beat: the pop)
--   the plain (built once and shared; put back at the end): Plain = {
--       Ground = { BasePart }, Crater = { BasePart }, Rubble = { BasePart }, Columns = { BasePart }, Water = { BasePart },
--       Storm = { BasePart } the wall of storm round the horizon, Far = { BasePart } the landmarks beyond it,
--       Home = { [BasePart] = CFrame } where each stands, in world space,
--       Show(on, group?)   the whole plain or one group ("Rubble" ...)   Rest() every part back home
--       Rain(rate 0..1, time? 0..1, up?)   how hard it rains, how fast the drops move (0 = they hang in the air), upward }
--   the picture: Light(values, seconds) as LightingFx.TweenTo   Sky(name | { six ids }, orientation?) a skybox: "Storm", "Day", "Morning",
--     "Gold", "Orbit", "Nebula"; it shows, with its light, some 0.25 s after the call and in one step: change it under
--     a flash or while the storm is still shut   Veil(alpha, color?) a full screen cover   Flash(color?, strength?)
--     Prop(name, cf?, scale?, parent?) -> Model?   a copy of an installed model (ReplicatedStorage.Assets), still, no
--     collisions, its pivot at a set CFrame, in env.Folder; nil while it is not installed
--   Sfx(key, opts), Shake(magnitude, seconds), Card("Name" | "Odds" | "Size")   sounds that loop stop by themselves at the end
--   more hands on it: Punch(k) the lens kicks in by k and springs back; Tremble(0..1) the player shakes, Face("calm" | "awe" |
--     "laugh" | "wince"); Avatar.Head(), Avatar.Hand(left?) WORLD points for a shot or a bolt; Set = Pets/RevealSet (Glow, Strike,
--     Wave, Pebbles in its storm and stones; Open(u) parts the storm, Paint(group, color, k)), Stage = Pets/RevealStage (Dust,
--     Shockwave, Bolt, GodRays), open for this film
local ContentProvider = game:GetService("ContentProvider")
local HttpService = game:GetService("HttpService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Pets = script.Parent :: Instance
local Client = Pets.Parent :: Instance
local function need(parent: Instance, name: string): any
	return require(parent:WaitForChild(name) :: ModuleScript) :: any
end
local PetsConfig = need(ReplicatedStorage:WaitForChild("Config"), "PetsConfig")
local LuckMath = need(ReplicatedStorage:WaitForChild("Shared"), "LuckMath")
local Film = need(Client:WaitForChild("Cine"), "Film")
local FilmSpeed = need(Client:WaitForChild("Cine"), "FilmSpeed")
local BossFilm = need(Client:WaitForChild("Cine"), "BossFilm")
local CloudCover = need(Client:WaitForChild("UI"), "CloudCover")
local PenOffer = need(Client:WaitForChild("UI"), "PenOffer")
local FXKit = need(Client:WaitForChild("Flight"), "FXKit")
local LightingFx = need(Client:WaitForChild("Flight"), "LightingFx")
local RevealDouble = need(Pets, "RevealDouble")
local RevealSet = need(Pets, "RevealSet")
local RevealStage = need(Pets, "RevealStage")
local SizeBeat = need(Pets, "SizeBeat")
local StormClouds = need(Pets, "StormClouds")

local RevealFilm = {}

local V = Vector3.new
local SPACE = CFrame.new(-9000, 3000, 6000)
local STEP, LENS = "RevealFilmStep", "RevealFilmLens"
local AIR = 1.2 -- studs PetVisualController lifts a pet in its air gait (taken back, so that PetAt is always its feet)
local BELOW = CFrame.new(0, -260, 0) -- a black twin waits in the world, under the plain: straight from nowhere its body came in a few frames after its eyes
local SPAN = 3.6 -- a Normal pet's least length in the film, studs
local ASIDE: { [string]: CFrame } = { SunScarab = CFrame.Angles(0, math.rad(-62), 0) } -- its ball hides it from the front: it stands half in profile
local HOLLOW = Color3.fromRGB(20, 10, 46) -- the inside of the cloud between two knocks
local STUDIO = RunService:IsStudio()
local QUICK = 1.7 -- seconds of the quick reveal's one picture, for a pet without a number
local STORM = Color3.fromRGB(120, 134, 178) -- the light on the clouds between the storm and a boss's entrance

local current: any = nil -- the film that runs
local stood: any = nil -- a set that stands ready for the next one

-- the last way out: no world loads. The cloud bursts and the pet stands there
local BARE: any = { Length = 3.6, Short = 2.6, Settle = 1, SettleShort = 0.8 }
function BARE.Film(env: any, _short: boolean): any
	local size: Vector3 = env.PetSize
	local d = env.Dist(math.max(size.Y, size.X * 0.6), 45, 0.36) + 2
	return { Shots = { { At = 0, Mm = 45, Hand = 0.3, Cam = { V(4, 3.4, d * 1.25), V(1.5, 2.8, d) }, Look = V(-1, size.Y * 0.3, 0) } }, Cues = {
		{ At = 0.05, Keep = true, Sfx = "HitMagic", Do = function()
			env.Cloud.Pop(3)
			env.Cloud.Hide()
			env.PetAt(CFrame.lookAt(env.Marks.Pet, env.Marks.Pet + V(0, 0, 1)))
			env.PetShow(true)
			env.Act("joy", 0.25)
			env.Light({ Brightness = 2, Ambient = Color3.fromRGB(110, 120, 140), OutdoorAmbient = Color3.fromRGB(150, 160, 180) }, 0.6)
		end },
		{ At = 1.2, Do = function()
			env.Card("Name")
		end },
	} }
end

-- which rarity's world a pet is revealed in: its own; an event's rarity has that of its Like, or the one its pet names (PetDef.World); a pet of
-- its section's two lowest rarities Common's
local function worldName(species: string?, rarity: string, zone: number?): string
	local def = PetsConfig.ById[species or ""]
	return if def and def.World then def.World elseif def and PetsConfig.Rung(def.Id, zone) == 1 then "Common" else PetsConfig.Like(rarity)
end
local function worldOf(rarity: string): any
	local dir = Pets:FindFirstChild("RevealWorlds")
	for _, name in { rarity, "Mythic" } do
		local m = dir and dir:FindFirstChild(name)
		if m and m:IsA("ModuleScript") then
			-- a module that waits for a missing neighbour never returns: the pet does not wait with it
			local w: any = "it still waits for something"
			local back = false
			task.spawn(function()
				local _, r = pcall(require, m)
				w, back = r, true
			end)
			local from = os.clock()
			while not back and os.clock() - from < 3 do
				task.wait()
			end
			if type(w) == "table" and type(w.Film) == "function" then
				return w
			end
			warn("[RevealFilm] world " .. name .. " did not load: " .. tostring(w))
		end
	end
	return BARE
end

function RevealFilm.Prepare(speciesId: string?, rarity: string?, zone: number?)
	if speciesId then
		task.spawn(BossFilm.Load, speciesId)
	end
	rarity = if rarity then worldName(speciesId, rarity, zone) else nil
	local list: { Instance } = {}
	if not stood then
		local set = RevealSet.New(SPACE, false, FXKit.DeviceScale < 1)
		stood = set
		list = { set.Folder }
		table.move(set.Plain.Far, 1, #set.Plain.Far, #list + 1, list) -- it is not in the folder until the storm opens, and then it must be there at once
		task.spawn(set.Preload, { "Storm" })
	end
	task.spawn(function()
		local assets = ReplicatedStorage:FindFirstChild("Assets")
		local dir = assets and assets:FindFirstChild("RevealWorlds")
		local own = dir and dir:FindFirstChild(rarity or "")
		if own and worldOf(rarity :: string) ~= BARE then
			table.insert(list, own)
		end
		pcall(function()
			ContentProvider:PreloadAsync(list)
		end)
	end)
end

function RevealFilm.Close()
	local f = current
	current = nil
	if f then
		f.close()
	end
	if stood then
		stood.Destroy()
		stood = nil
	end
end

function RevealFilm.Rarest(pets: { any }): any
	local sorted = need(Pets, "AllOfThem").Sorted(pets)
	return sorted[#sorted]
end

-- the whole film: a pet of its section's two rarest rarities, and the first one he buys of one that is only sold
local function whole(data: any, rung: number, State: any): boolean
	local def = PetsConfig.ById[data.SpeciesId]
	local n = 0
	for _, pet in if def and def.Exclusive then State.Profile.OwnedPets or {} else {} do
		n += if pet.SpeciesId == data.SpeciesId then 1 else 0
	end
	return rung == 3 and n <= 1
end

function RevealFilm.Play(p: any): any
	local RevealRamp, Takes = need(Pets, "RevealRamp"), need(Pets:WaitForChild("RevealWorlds"), "Takes") -- (looked up for every film: a test puts newer ones in, tools/film_lab.py)
	local set = stood
	stood = nil
	RevealFilm.Close()
	local State = need(Client, "ClientState")
	local pvc = need(Client, "PetVisualController")
	local camera = need(Client, "CameraController")
	local RevealUI = need(Client:WaitForChild("UI"), "RevealUI")
	local data = p.Pet or RevealFilm.Rarest(p.All)
	local rarity = if PetsConfig.Rarities[data.Rarity] then data.Rarity else "Common"
	local rar = PetsConfig.Rarities[rarity]
	rarity = worldName(data.SpeciesId, rarity, data.Zone)
	local rung = PetsConfig.Rung(data.SpeciesId, data.Zone)
	local low = rung == 1
	local calm, phone = false, FXKit.DeviceScale < 1 -- Reduce Shakes leaves the films whole (2027-01-01): CameraController, Cine/Film and the flashes ask for it themselves
	local short = p.Only == true or low or not (if p.First == nil then whole(data, rung, State) else p.First)
	local all = if p.Only or #(p.All or {}) > 1 then p.All or { data } else nil
	local boss = not short and not p.Quick and BossFilm.Has(data.SpeciesId)
	local light = p.Light or LightingFx.Capture()
	if not set then
		stood = nil
		RevealFilm.Prepare(data.SpeciesId, rarity, data.Zone)
		set, stood = stood, nil
	end
	if not set then -- closed while its world loaded
		return { Close = function() end }
	end

	local f: any = { closed = false, done = false, phase = "ramp", clock = 0, busy = 0, punch = 0, breath = 0, breathTo = 0, pull = 1, pullTo = 1, give = 0, aside = 0, stand = CFrame.identity, dip = 0, dipTo = 0, rise = 0, riseTo = 0, open = 1, openTo = 1, ready = false, late = 0, landBy = 0, veil = 2,
		lift = p.Open, liftAt = if p.Only then math.huge else 0,
		veilFor = 0.6, veilColor = Color3.fromRGB(12, 16, 28), storm = 0, view = SPACE, fov = 40, said = {}, shown = {}, kd = 0, ks = 0, log = {} }
	current = f
	local handle = { Skipped = false, Close = function()
		if current == f then
			RevealFilm.Close()
		end
	end }
	f.skipped = p.Quick == true
	-- an error in one part of the picture must not cost the player the pet: say it once, go on
	local function guard(what: string, fn: any, ...: any): any
		if not fn then
			return nil
		end
		local ok, r = pcall(fn, ...)
		if not ok and not f.said[what] then
			f.said[what] = true
			warn("[RevealFilm] " .. rarity .. " " .. what .. ": " .. tostring(r))
		end
		return if ok then r else nil
	end
	local function ui(name: string, ...: any): any
		return guard("RevealUI." .. name, RevealUI[name], ...)
	end
	-- on the film's own clock, so that faster films hurry it too; a skip drops what waits
	local later: { { At: number, Do: () -> () } } = {}
	local function after(seconds: number, fn: () -> ())
		table.insert(later, { At = f.clock + seconds, Do = fn })
	end

	local function cut() -- a boss's film that plays in the middle of this one, first: it puts back what it found
		if f.guest then
			f.guest.Cut()
			f.guest = nil
		end
	end
	function f.close() -- until the film stands (the full one is below): a pet that cannot be built must not leave the storm up
		f.closed = true
		pvc.SpawnRevealPets({}, SPACE)
		RevealStage.End()
		set.Destroy()
		LightingFx.Restore(light, 0)
	end

	local world = worldOf(rarity)
	local brisk = short or world.Lead ~= nil
	if brisk then
		f.veil, f.veilFor, f.storm = if low then 1.1 else 1.6, 0.32, 0.17
	end
	set.Take()
	set.Sky("Storm")
	set.Light(RevealSet.STORM_LIGHT, 0)
	RevealStage.Open(rarity, calm)

	------------------------------------------------------------------------------------------------ env: the place
	-- the whole film is played slower than it is written (owner, 2026-12-22: "slow down some of the cutscenes"), and no shot under 1.4 s
	local rank = if low then 1 else rar.Tier -- the two lowest of a section are as quiet as a Common, whatever they are called
	local env: any = { Pace = if brisk then (if rank <= 5 then 1 else 0.85) elseif rar.Tier <= 5 then 1.15 else 1.06, Least = if brisk then nil else 1.4,
		Space = SPACE, Folder = set.Folder, Calm = calm, Short = short, Phone = phone, SpeciesId = data.SpeciesId, Rarity = rarity,
		Tier = rank, Color = rar.Color, Data = data, Plain = set.Plain, Set = set, Stage = RevealStage, Rate = FilmSpeed.Rate() }
	function env.At(v: Vector3): Vector3
		return SPACE * v
	end
	function env.AtCF(cf: CFrame): CFrame
		return SPACE * cf
	end
	function env.Dist(height: number, mm: number, share: number): number
		return mm * height / (24 * share)
	end
	env.Light, env.Sky, env.Prop = set.Light, set.Sky, set.Prop
	function env.Sfx(key: string, opts: any?)
		State.PlaySfx(key, opts)
	end
	function env.Shake(m: number, s: number)
		State.Signals.CameraShake:Fire(m, s)
	end
	function env.Flash(color: Color3?, k: number?)
		ui("Flash", color or rar.Color, k)
	end
	function env.Veil(alpha: number, color: Color3?)
		f.veil = 0
		ui("Veil", alpha, color)
	end
	function env.Punch(k: number)
		f.punch = if FXKit.calm() then 0 else math.max(f.punch, k)
	end

	------------------------------------------------------------------------------------------------ env: the pet
	pvc.SpawnRevealPets({}, SPACE)
	local FRONT = CFrame.Angles(0, math.pi, 0) -- a pet at rest looks at the camera (+Z)
	local pets: { [Model]: any } = {}
	local function build(scale: number): Model?
		local d = table.clone(data)
		d.Scale = scale
		local m = pvc.SpawnAerialPet(d, SPACE * FRONT, 0, { Walk = true, GroundY = SPACE.Y, MinSpan = SPAN })
		if m then
			pets[m] = { home = m.Parent, air = false, shown = false, at = FRONT }
			pvc.SetRevealAir(m, true) -- no shadow on the ground of a pet that is not there
			m.Parent = nil
		end
		return m
	end
	local function boxOf(m: Model): Vector3
		local _, size = m:GetBoundingBox()
		return size
	end
	local size = PetsConfig.Sizes[PetsConfig.SizeAlias[data.SizeTier] or data.SizeTier or "Normal"] or PetsConfig.Sizes.Normal
	local full = tonumber(data.Scale) or 1
	local beat = SizeBeat.For(data, calm) -- nil below Large
	local grown = guard("pet", build, full)
	local pet = if beat and grown then guard("pet", build, full / size.Scale) or grown else grown
	if not pet then -- nothing to show: the card still tells it
		ui("ShowPet", data, 1, 1)
		RevealFilm.Close()
		return handle
	end
	env.Pet = pet
	env.PetSize = boxOf(pet)
	local function room(m: Model): number -- how far from it the player stands clear of its widest side
		local b = boxOf(m)
		return 4 + 0.5 * math.max(b.X, b.Z)
	end
	env.Marks = { Cloud = V(0, 2.1, 0), Pet = V(0, 0, 0), Avatar = V(-room(pet), 0, 1.5) }
	-- a phone's card is so large that its picture hid him in the last shot: there he stands farther left (this much in LastPictures, else `aside`)
	local small = (workspace.CurrentCamera :: Camera).ViewportSize.Y < 500
	env.Aside = if small then 0.6 * env.PetSize.X + 3 else 0.15 * env.PetSize.X -- (on a large screen only what its wings and tail swing out of its box)
	env.Take = Takes.For(env, p.Take or { Zone = p.Zone })
	function env.Either(a: any, b: any): any
		return if env.Take.N % 2 == 0 then a else b
	end
	env.After = after
	local giveWay = (if grown == pet then 1 else 1.12) * room(grown) - room(pet) -- the player steps back this far while it grows (and a little more: a giant's wing swings far out of its box)
	local big = boxOf(grown)
	local far = size.Scale ^ 0.62 -- the camera backs off less than the pet grows, so it is seen to grow; up to half as far again for a tall one (drive)
	set.Room(0.5 * math.max(big.X, big.Z))
	local tops: { Vector3 } = {} -- the upper corners of the grown pet's parts, in its own space: what may touch the top of the picture
	if beat then
		local home = grown:GetPivot()
		for _, d in grown:GetDescendants() do
			if d:IsA("BasePart") and d.Transparency < 1 then
				for i = 0, 7 do
					local corner = V(if i % 2 == 0 then 0.5 else -0.5, if i % 4 < 2 then 0.5 else -0.5, if i < 4 then 0.5 else -0.5)
					local at = home:PointToObjectSpace(d.CFrame * (d.Size * corner))
					if at.Y > 0.4 * big.Y then
						table.insert(tops, at)
					end
				end
			end
		end
	end

	local function of(m: Model?): (Model, any)
		local q = m or env.Pet
		return q, pets[q]
	end
	function env.PetShow(on: boolean, m: Model?)
		local q, s = of(m)
		s.shown, s.waits = on == true, false
		q.Parent = if on then s.home else nil
		pvc.SetRevealAir(q, if on then s.air else true)
		env.PetAt(s.at, q)
	end
	function env.PetAt(cf: CFrame, m: Model?)
		local q, s = of(m)
		s.at = cf
		cf *= ASIDE[data.SpeciesId] or CFrame.identity
		pvc.MoveRevealPet(q, SPACE * (if s.waits then BELOW elseif s.air then cf * CFrame.new(0, -AIR, 0) else cf), true)
	end
	function env.PetAir(on: boolean, m: Model?)
		local q, s = of(m)
		s.air = on == true
		if s.shown then
			pvc.SetRevealAir(q, s.air)
		end
		env.PetAt(s.at, q)
	end
	function env.PetPose(name: string, seconds: number?, m: Model?)
		pvc.SetRevealPose((of(m)), name, seconds)
	end
	function env.PetLook(point: Vector3?, m: Model?)
		pvc.SetRevealLook((of(m)), if point then SPACE * point else nil)
	end
	function env.PetBlack(on: boolean, rim: Color3?, m: Model?)
		pvc.SetRevealSilhouette((of(m)), on, rim)
	end
	function env.PetTrick(m: Model?)
		pvc.PlayPetTrick((of(m)))
	end
	function env.PetMove(on: boolean, m: Model?)
		pvc.PlayPetMove((of(m)), on)
	end
	function env.Twin(times: number, black: boolean?): Model?
		local m = build(full / (if beat then size.Scale else 1) * times)
		if m and black then
			for _, d in m:GetDescendants() do
				if d:IsA("BasePart") then
					d.Color = Color3.new()
					if d:IsA("MeshPart") then
						d.TextureID = "" -- a texture hides the part's own colour
					end
				elseif d:IsA("ParticleEmitter") or d:IsA("Light") or d:IsA("Highlight") then
					(d :: any).Enabled = false
				end
			end
			pets[m].waits, m.Parent = true, pets[m].home
		end
		if m then
			env.PetAir(true, m)
		end
		return m
	end

	------------------------------------------------------------------------------------------------ env: the player and the cloud
	local D = guard("double", RevealDouble.New, SPACE, set.Folder, calm)
	env.Avatar = { Model = D and D.Model, Rig = D and D.Rig, Root = D and D.Root, Height = if D then D.Height else 5.4 }
	env.Avatar.Head = function(): Vector3
		return if D then D.HeadAt() else SPACE * (env.Marks.Avatar + V(0, 4.7, 0))
	end
	env.Avatar.Hand = function(left: boolean?): Vector3
		return if D then D.HandAt(left) else SPACE * (env.Marks.Avatar + V(0.6, 3, 0.4))
	end
	for name, own in { Act = "Act", Gaze = "Gaze", Wings = "Wings", Tremble = "Tremble", Face = "Face", Mark = "Mark" } do
		env[name] = if D then D[own] else function() end
	end
	function env.AvatarAt(cf: CFrame)
		f.stand = cf
		if D then
			D.At(cf - V(f.give + f.aside, 0, 0))
		end
	end
	env.AvatarAt(CFrame.lookAt(RevealRamp.STAND, V(0, 0, 0)))
	env.Gaze(function(): Vector3
		return env.Cloud.Core()
	end)

	local C = StormClouds.New(SPACE, { { Tier = rar.Tier, SpeciesId = data.SpeciesId, God = p.God } }, { V(0, 0, 0) }, calm, env.Sfx, pvc)
	C.Settle(1)
	local gone, popped, goneAt, form = false, false, -1, 1
	-- the pick keeps the hollow lit so the shape inside reads; here it lies dark between the knocks and fills with their colour
	local hollow: BasePart?, window: SurfaceGui? = nil, nil
	for _, d in workspace:GetChildren() do -- the last one is this film's own
		if d.Name == "RescueStormClouds" then
			hollow = d:FindFirstChild("Core", true) :: BasePart?
			local board = d:FindFirstChild("Backdrop", true)
			window = board and board:FindFirstChildOfClass("SurfaceGui") :: SurfaceGui?
		end
	end
	local glow, tint = 0, rar.Color
	env.Cloud = {
		Core = function(): Vector3
			return SPACE:PointToObjectSpace(C.CoreAt(1))
		end,
		Show = function(color: Color3?, bright: number?)
			C.Show(1, color, bright)
			glow, tint = math.clamp(bright or 1, 0, 1), color or tint
		end,
		Shape = function(k: number)
			C.Shape(1, math.clamp(k, 0, 1))
		end,
		Side = function(way: number)
			C.Dent(1, way)
		end,
		-- a blow from inside: it springs back by itself
		Knock = function(dent: number, shake: number)
			f.kd, f.ks = math.max(f.kd, dent), math.max(f.ks, shake)
		end,
		Leak = function(n: number, reach: number, alpha: number)
			C.Leak(1, n, reach, alpha, env.Avatar.Head())
		end,
		Lift = function(studs: number)
			C.Lift(1, studs)
		end,
		Form = function(k: number)
			if not gone and not popped then
				form = k
				C.Form(1, k)
			end
		end,
		Bolts = function()
			if not gone then
				C.Bolts(1)
			end
		end,
		At = function(cf: CFrame?)
			C.Air(1, if cf then SPACE * cf * FRONT else nil)
		end,
		Pop = function(power: number)
			if not gone or goneAt == f.clock then -- a world that hides it and pops it in one beat means the pop
				popped = true
				C.Form(1, form)
				C.Show(1, tint, glow)
				C.Pop(1, power)
				C.Leak(1, 0, 1, 0)
				if window then
					window.Enabled = false -- the storm in the hollow is a picture on a board: its corners show as the puffs part
				end
			end
		end,
		Hide = function()
			if not gone then
				gone, goneAt = true, f.clock
			end
			if not popped then -- the puffs of a popped one fly apart and fade by themselves
				C.Form(1, 0)
			end
			C.Show(1, nil, 0)
			C.Leak(1, 0, 1, 0)
			C.Shape(1, 0)
		end,
	}
	C.Shape(1, 0.1)

	------------------------------------------------------------------------------------------------ the facts, one at a time
	local function grow(at: "beat" | "now")
		if not beat or env.Pet == grown then
			return
		end
		local small, s = env.Pet, pets[env.Pet]
		env.PetAt(s.at, grown)
		env.PetAir(s.air, grown)
		env.PetShow(false, small)
		env.PetShow(true, grown)
		env.Pet = grown
		f.pullTo = far
		if at == "beat" then
			env.Act("awe", 0.25)
			env.Face("awe")
			env.Gaze(env.Marks.Pet + V(0, 0.8 * big.Y, 0))
			SizeBeat.Play(beat, { data = data, model = grown, pvc = pvc, stage = RevealStage, sfx = env.Sfx, ui = ui, calm = calm })
		else
			f.pull, f.give = f.pullTo, giveWay
		end
	end
	local function hold(seconds: number)
		f.busy = math.max(f.busy, f.clock + seconds)
	end
	local function tell(what: string)
		guard("OnBeat", env.OnBeat, what)
	end
	function env.Card(fact: string)
		if f.shown[fact] or f.closed or (fact == "Size" and (f.clock < f.landBy or env.Giant)) then -- (a giant has no size of its own to tell)
			return
		end
		f.shown[fact] = true
		local tier = (env.Tier - 1) / 12
		local brief = if low then 0.45 else 1 -- how long what he has just read stands
		if fact == "Name" then
			ui("ShowPet", data, 1, 1)
			if tonumber(data.OneIn) then
				ui("CardOdds", false)
			end
			env.Sfx("BannerSlam", { Volume = 0.55 + 0.25 * tier })
			env.Punch(0.05 + 0.05 * tier)
			tell("Name")
			hold(1.5)
		elseif fact == "Odds" then
			local n = tonumber(data.OneIn)
			if not n then
				env.Card("Size")
				return
			end
			local secs, rate = LuckMath.CountSeconds(LuckMath.ShownOneIn(n, data), rung), FilmSpeed.Rate()
			local heard, stops = 0, 0
			f.counting = true
			ui("TapSkips", false)
			local function landed()
				f.counting, f.landBy = false, 0
				ui("TapSkips", not low)
				tell("Land")
				after(0.75 * brief, function()
					ui("HideOdds", 0.2)
					ui("CardOdds", true)
				end)
				after(1.1 * brief, function()
					env.Card("Size")
				end)
				hold(if low then 0.25 else 0.95)
			end
			tell("Count")
			-- owner, 2026-12-22: "a slow / count up reveal(integers only)": a tick for every number that is seen, higher and higher;
			-- where it seems to stop a heart beats, the second time longer and louder; the landing hits by the rarity
			local counts = ui("ShowOdds", data, 0.12, secs, true, function(i: number, all: number, _v: number, wait: number)
				if f.closed then
					return
				elseif i < all then
					local u = i / all
					if os.clock() - heard > 0.07 then
						heard = os.clock()
						env.Sfx("TimingTick", { Volume = 0.22 + 0.16 * u, Pitch = 0.9 + 0.8 * u })
					end
					if wait > 0.4 and i > 2 then
						stops += 1
						local loud = 0.35 + 0.35 * tier + 0.1 * (stops - 1)
						env.Sfx("Heartbeat", { Volume = loud })
						if wait > 0.9 then
							after(0.55 * FilmSpeed.Rate(), function()
								env.Sfx("Heartbeat", { Volume = 1.2 * loud, Pitch = 1.08 })
							end)
						end
						f.breathTo = if calm then 0 else 0.03 + 0.04 * stops -- the lens creeps in while it holds back
						tell("Stop")
					elseif f.breathTo > 0 then
						f.breathTo = 0.03
					end
					return
				end
				f.breathTo = 0
				env.Sfx("RevealPop", { Volume = 0.5 + 0.2 * tier, Pitch = 1.1 })
				if env.Tier >= 5 then
					env.Sfx("MusicReveal", { Land = 0.05 }) -- the whole orchestra, where a skip has left it out
				end
				if env.Tier >= 4 then
					env.Sfx("HitBoom", { Volume = 0.25 + 0.4 * tier, Big = env.Tier >= 5 })
				end
				env.Punch(0.05 + 0.08 * tier)
				env.Shake(0.4 + 1.2 * tier, 0.25 + 0.2 * tier)
				landed()
			end)
			if counts then
				f.landBy = f.clock + 2 * (secs + 2) -- should it never land, the film goes on
				hold(rate * (secs + 1))
			else
				landed()
			end
		elseif fact == "Size" and size ~= PetsConfig.Sizes.Normal then
			if beat then
				grow("beat")
				hold(beat.Secs + 1.5 * brief)
			else
				ui("SizeSlam", string.upper(data.SizeTier) .. "!", size.Pair[1], size.Pair[2], 0)
				env.Sfx("BannerSlam", { Volume = 0.45 })
				env.Punch(0.05)
				hold(if low then 0.9 else 1.4)
			end
		end
	end

	------------------------------------------------------------------------------------------------ the two films
	task.spawn(function()
		guard("world Prepare", world.Prepare, env)
		f.ready = true
	end)
	local function filmOf(o: any, length: number): any
		o.Space, o.Length, o.Pace, o.Least = SPACE, length, env.Pace, env.Least
		o.Sfx, o.Shake = env.Sfx, env.Shake
		return Film.new(o)
	end
	local function note(what: string, n: number, t: number)
		local shot = string.format("%s %d", what, n)
		if STUDIO and f.noted ~= shot then
			f.noted = shot
			table.insert(f.log, string.format("%s%d@%.2f", what, n, t))
			table.insert(f.log, string.format("(%.2f s)", f.clock))
			Players.LocalPlayer:SetAttribute("RevealFilmShot", shot)
		end
	end
	local ramp = RevealRamp.New(env, short, world.Lead)
	f.film = filmOf(ramp, ramp.Length)
	f.rampLength = ramp.Length

	local function open()
		RevealRamp.End(env)
		f.film.stopped = true -- not Stop: the beds and the colours run on into the world
		f.worldAt = f.clock
		local made = guard("world Film", world.Film, env, short)
		if not made then
			world = BARE
			made = BARE.Film(env, short)
		end
		f.made = made
		local first = made.Shots[1]
		first.Grade = first.Grade or { In = 0.8 } -- the storm's own colours go with the storm
		f.shift = made.Shift or 0 -- this version takes that much longer than the world's own
		local ok, film = pcall(filmOf, made, made.Length or (if short then world.Short else world.Length))
		if not ok then
			warn("[RevealFilm] " .. rarity .. " world Film: " .. tostring(film))
			world, f.shift = BARE, 0
			film = filmOf(BARE.Film(env, short), BARE.Length)
		end
		f.film, f.phase = film, "world"
		film:Step(0)
	end
	-- the world goes on moving behind them, but the two it was made for are out of its hands -> what they were led by
	function f.take(): any
		local own = table.clone(env)
		for _, name in { "AvatarAt", "Act", "Mark", "Gaze", "Wings", "Tremble", "Face", "PetAt", "PetShow", "PetAir", "PetPose", "PetLook", "PetBlack", "PetTrick", "PetMove" } do
			env[name] = function() end
		end
		return own
	end
	-- the others: he rubs his eyes, and all of them stand here, in this world as its last picture left it
	local function together()
		table.clear(later)
		SizeBeat.Stop()
		ui("ClearFilm") -- the one pet's card goes, the film's bars stay
		ui("FilmSpot", true)
		for m in pets do
			env.PetShow(false, m)
		end
		f.take()
		local film = f.film
		film:Jump(film.Length)
		need(Pets:WaitForChild("RevealWorlds"), "RareWorldKit").Row(env)
		f.veil = 0
		if p.Only then
			env.Cloud.Hide()
			env.Sfx("FilmEnd") -- what the world began to play for its opening
			f.liftAt = os.clock() + 0.4 -- its sky shows by then
		elseif calm then
			f.veil, f.veilFor, f.veilColor, f.storm = 0.9, 0.35, rar.Color:Lerp(Color3.new(1, 1, 1), 0.7), nil
		end
		ui("Veil", f.veil, f.veilColor)
		f.row = guard("AllOfThem", need(Pets, "AllOfThem").New, { Env = env, Pets = all, D = D, Pvc = pvc, Ui = ui, From = if p.Only then -0.35 else 0 })
		if not f.row then
			f.done = true
			return
		end
		if p.Quick then
			f.row.Skip()
		end
		f.rowAt = f.clock
		film.View = f.row.View -- the world's far things are placed for the lens that sees them
		for _, name in { "FilmFocus", "FilmWhip" } do
			local e = Lighting:FindFirstChild(name) :: any
			if e then
				e.Enabled = false
			end
		end
		task.delay(0.4, function()
			if not f.closed and f.row and not f.row.Counting then
				ui("TapSkips", true)
			end
		end)
	end
	local function skip()
		if f.done or f.counting then
			return -- a click at the two buttons or in the leave is not the film's; and no tap touches the count
		end
		if f.row then
			if f.row.Skip() then
				handle.Skipped = true
				ui("TapSkips", false)
			end
			return
		end
		if f.guest then
			f.guest.stop = f.guest.stop or "skip"
			return
		end
		if f.closed or f.clock < 1 or f.skipped and not f.shown.Odds or f.over then
			return
		end
		f.over = f.shown.Odds == true -- he has his number: on to the end
		f.skipped, f.settled, handle.Skipped = true, false, true
		ui("TapSkips", false)
		env.Sfx("FilmEnd")
	end
	-- the settled picture: the pet beside him with its card. Without its number yet the count begins here; else everything is told
	local function settle()
		f.settled = true
		if not f.jumped then
			f.jumped = true
			if f.phase == "ramp" then
				open()
			end
			f.film:Jump((if short then world.SettleShort or world.Short else world.Settle or world.Length) + f.shift)
			env.Cloud.Hide()
			env.PetBlack(false)
			env.PetShow(true)
			f.veil, f.veilFor, f.veilColor, f.storm = 0.9, 0.4, rar.Color:Lerp(Color3.new(1, 1, 1), 0.7), nil
		end
		table.clear(later)
		f.landBy, f.breathTo = 0, 0
		ui("HideOdds", 0)
		SizeBeat.Stop()
		if f.shown.Odds then
			ui("CardOdds", true)
			tell("Land")
			grow("now")
			f.shown = { Name = true, Odds = true, Size = true }
			hold(0.4)
			return
		end
		if not f.shown.Name then
			ui("ShowPet", data, 1, 1)
			if tonumber(data.OneIn) then
				ui("CardOdds", false)
			end
		end
		f.shown = { Name = true, Size = p.Quick }
		if p.Quick then
			grow("now")
		end
		if tonumber(data.OneIn) then
			tell("Skip")
			hold(0.5)
		else
			tell("Land")
			hold(QUICK)
		end
	end

	local function look() -- the lens is this film's
		camera.SetMode("Cutscene")
		camera.SetCutsceneShot({ Focus = SPACE.Position, Yaw = 0, Distance = 10, Height = 4, Drive = f.drive })
		ui("FilmSpot", true)
	end
	-- a boss: its own film behind the clouds, there and back
	local function entrance()
		boss = false
		local told = table.clone(data)
		told.CountLater = tonumber(data.OneIn) ~= nil -- its words leave the number out: the count after it tells that
		local guest = BossFilm.Stage(told, { Pvc = pvc, Ui = RevealUI, Cam = camera, State = State, Calm = calm })
		guest.stop = if f.skipped then "skip" else nil
		f.guest = guest
		CloudCover.Look(STORM)
		CloudCover.Wind(true)
		CloudCover.Close()
		if f.closed then
			CloudCover.Open(0.5)
			return
		end
		f.away, f.veil = true, 0
		RevealRamp.End(env)
		ui("ClearFilm")
		ui("Veil", 0)
		ui("TapSkips", true)
		local how = guest.Run()
		if f.closed then
			return
		end
		local from = os.clock()
		while not f.ready and os.clock() - from < 2.5 do -- the world it goes on in
			task.wait()
		end
		if f.closed then
			return
		end
		f.guest, f.away = nil, false
		look()
		if how == "late" then -- its models did not come in time: the world's own film, as for any other
			f.skipped = false
			open()
		else
			ui("TapSkips", false)
			handle.Skipped = how == "skip"
			f.skipped = true
			settle()
		end
		CloudCover.Open(0.5)
		CloudCover.Look()
	end

	-- a phone, the world's own last picture: his right arm ends where the card's picture begins. At the cut by the lens as it comes to a stand, later
	-- only while the pet grows and the lens backs off
	local function aside(dt: number)
		local shot = f.phase == "world" and not env.Take.Live and not env.Giant and f.made.Shots[(f.film:Shot())]
		if not shot or shot.Name ~= "two" then
			return
		end
		local function last(v: any): any
			return if type(v) == "table" then v[#v] else v
		end
		local cf, fov, k = f.view, f.fov, 1 - math.exp(-dt * 5)
		if not f.left then
			local cam, at = last(shot.Cam), last(shot.Look)
			if typeof(cam) ~= "Vector3" or typeof(at) ~= "Vector3" then
				return
			end
			f.left, cf, fov, k = true, SPACE * CFrame.lookAt(cam, at), Film.fov(last(shot.Mm) or 35), 1
		elseif env.Pet ~= grown or not beat then
			return
		end
		local screen = (workspace.CurrentCamera :: Camera).ViewportSize
		local p = cf:PointToObjectSpace(SPACE * (f.stand.Position - V(f.give, 0, 0)))
		local wide = 2 * math.tan(math.rad(fov / 2)) * screen.X / screen.Y * math.max(-p.Z, 1) -- studs the picture holds from side to side where he stands
		f.aside += (math.clamp(p.X + 0.28 * wide + 2.8, 0, 1.2 * boxOf(env.Pet).X) - f.aside) * k -- (0.22 of the picture, and half of him with his arms: the lens still opens a little for the card)
		env.AvatarAt(f.stand)
	end

	------------------------------------------------------------------------------------------------ every frame
	local function step(dt: number)
		if f.closed or f.away then
			return
		end
		dt = math.min(dt, 0.1)
		local rate = FilmSpeed.Rate()
		f.clock += dt * rate
		if f.lift and os.clock() >= f.liftAt then
			task.spawn(f.lift)
			f.lift = nil
		end
		if p.Only and f.phase == "ramp" then -- behind the caller's cover
			f.late += dt
			if not f.ready and f.late < 2.5 then
				return
			end
			open()
			together()
		end
		local film = f.film
		guard("film", film.Step, film, dt)
		dt *= rate -- the film has done that for itself
		local k = if calm or f.row then 1 else film.Speed
		local sdt = dt * k
		f.speed = k * rate
		for i = #later, 1, -1 do
			if f.clock >= later[i].At then
				(table.remove(later, i) :: any).Do()
			end
		end
		local jump = STUDIO and f.ready and f.phase == "ramp" and not f.guest and Players.LocalPlayer:GetAttribute("QARevealFrom") -- a shot's name, or "world"
		if jump and boss then -- a test of the last two pictures, or of all that follows the knocks
			film:Jump(film.Length)
		elseif jump then
			open()
			film = f.film
			for _, s in f.made.Shots do
				if s.Name == jump then
					film:Jump(s.At)
				end
			end
			if jump == "hero" then
				env.Cloud.Hide()
				env.PetBlack(false)
				env.PetShow(true)
			end
		end
		if boss and (f.skipped or f.phase == "ramp" and film.T >= film.Length) then
			task.spawn(entrance)
		elseif f.guest then
			f.late += dt -- (the clouds are closing over the hush)
		elseif f.skipped and not f.settled and (f.ready or f.late > 2) then
			settle()
			film = f.film
		elseif f.phase == "ramp" and film.T >= film.Length then
			f.late += dt -- the world is still being built: the hush holds
			if f.ready or f.late > 2.5 then
				open()
				film = f.film
			end
		elseif f.skipped and not f.settled then
			f.late += dt
		end
		if f.phase == "ramp" then
			guard("ramp", RevealRamp.Step, env, film, sdt)
			if f.ready then
				guard("world Wait", world.Wait, env, film, sdt)
			end
		else
			guard("world Step", world.Step, env, film, sdt)
			if not f.row then
				guard("Takes", Takes.Step, env, sdt)
			end
		end
		if f.leave then
			guard("leave", f.leave.Step, dt)
		elseif f.row then
			guard("row", f.row.Step, if f.lift then 0 else dt)
			note("row", f.row.Shot, f.clock - f.rowAt)
			f.done = f.done or f.row.Done or f.clock > f.rowAt + 2 * (8 + 2 * #all)
		else
			note(f.phase, (film:Shot()), film.T)
		end
		-- what the film left out is told after it
		if f.phase == "world" and not f.row and not f.done and (f.settled or film.T >= film.Length) and f.clock >= math.max(f.busy, f.landBy) then
			local left = nil
			for _, fact in { "Name", "Odds", "Size" } do
				if not f.shown[fact] then
					left = fact
					break
				end
			end
			if left then
				env.Card(left)
			elseif all then
				together()
				guard("world Step", world.Step, env, film, 1e-3) -- its backdrop turns to the new lens before this frame is drawn
			else
				f.done = true
			end
		end
		f.kd, f.ks = f.kd * math.exp(-dt * 9), f.ks * math.exp(-dt * 7)
		C.Knock(1, f.kd, f.ks)
		if D then
			D.Step(sdt)
		end
		C.Step(sdt)
		if hollow then
			hollow.Color = HOLLOW:Lerp(tint, glow ^ 0.8)
		end
		set.Step(sdt, f.view)
		pvc.StepReveal(sdt)
		SizeBeat.Step(dt)
		f.pull = if calm and f.pullTo - f.pull > 0.15 then f.pullTo else f.pull + (f.pullTo - f.pull) * (1 - math.exp(-dt * 5)) -- (Reduced Motion: a cut in place of the way back)
		if giveWay > 0 and env.Pet == grown then
			f.give += (giveWay - f.give) * (1 - math.exp(-dt * 5))
			env.AvatarAt(f.stand)
		end
		if small then
			aside(dt)
		end
		f.dip += (f.dipTo - f.dip) * (1 - math.exp(-dt * 7))
		f.rise += (f.riseTo - f.rise) * (1 - math.exp(-dt * 14))
		f.open = if calm and math.abs(f.openTo - f.open) > 0.12 then f.openTo else f.open + (f.openTo - f.open) * (1 - math.exp(-dt * 7))
		f.punch *= math.exp(-dt * 8)
		f.breath += (f.breathTo - f.breath) * (1 - math.exp(-dt * (if f.breathTo > 0 then 1.5 else 10)))
		if f.veil > 0 then
			f.veil = math.max(0, f.veil - dt / f.veilFor)
			f.storm = f.storm and f.storm + (if calm then 0 else dt)
			ui("Veil", math.min(1, f.veil), f.veilColor, f.storm) -- over 1 it holds: the engine works a new sky into its light for most of a second
		end
	end
	local function drive(): (CFrame, number)
		if f.leave then
			f.view, f.fov = f.leave.View()
			return f.view, f.fov
		elseif f.row then
			f.view, f.fov = f.row.View()
			return f.view, f.fov
		end
		local ok, cf, fov = pcall(f.film.View, f.film)
		if ok then
			if f.pull ~= 1 then
				local feet = SPACE * env.Marks.Pet
				local away = (cf.Position - feet) * f.pull
				if env.Tier <= 6 then -- from 84 studs on the stones of the garden stand before the pet: it comes nearer and sees as much more (as LastPictures' lens)
					local h = 2 * math.tan(math.rad(fov / 2))
					local all = h * away.Magnitude
					local wide = math.max(h, math.min(all / 62, 1.5), all / 84)
					away *= h / wide
					fov = math.deg(2 * math.atan(wide / 2))
				end
				-- from so far off a lens that lies low sees only the bare ground before it: it rises to a tenth of the way
				local up = 0.1 * away.Magnitude * math.clamp((f.pull - 1) / math.max(far - 1, 0.01), 0, 1)
				cf = cf.Rotation + feet + V(away.X, math.max(away.Y, up), away.Z)
			end
			-- the card must not hide the pet: the lens dips until the feet stand on its edge (a phone's card is the taller one), and
			-- opens as far as a tall pet needs to keep its head clear of the top bar, or closes in on a low one, but only in the
			-- first picture with the card: the next one shows the player too. A grown pet (up to 7 times, 2026-12-23) stands above the
			-- card, not behind its edge, or the player, small beside it, is hidden; the lens may tip up for that, and where opening it
			-- is not enough for the head the camera goes farther back
			-- A giant (env.Giant, RevealWorlds/LookUp) is framed by its own lens: he stands at its foot
			local plate = if f.shown.Name and not env.Giant then guard("PlateTop", RevealUI.PlateTop) else nil
			if f.shown.Name and env.Giant then
				local n = f.film:Shot()
				f.cardShot, f.dipShot, f.open, f.openTo, f.dip, f.dipTo, f.rise, f.riseTo = f.cardShot or n, n, 1, 1, 0, 0, 0, 0
			end
			if plate then
				local huge = beat ~= nil and env.Pet == grown
				local at, box = SPACE * pets[env.Pet].at, if huge then big else env.PetSize
				local p = cf:PointToObjectSpace(at.Position)
				local h = 2 * math.tan(math.rad(fov / 2))
				local stand = plate - (if huge then 0.08 else 0.02) -- where the feet belong
				local n = f.film:Shot()
				f.cardShot = f.cardShot or n
				-- how much of the picture's height the pet may fill: the rarest tiers' border hangs into it, and in the first picture with the card it hops
				-- and stretches (a creature of today is tall enough to lose its head by that)
				local fill = plate - (if not huge and n ~= f.cardShot then 0.11 elseif rar.Tier > 6 then 0.25 else 0.19)
				local high, need = 0, 0 -- how much of it it does fill, and from how far it would fit
				for _, c in if huge then tops else { at:PointToObjectSpace(at.Position + V(0, box.Y, 0.4 * box.Z)) } do -- the head is nearer to the lens than the middle
					local q = cf:PointToObjectSpace(at * c)
					high = math.max(high, (p.Y / p.Z - q.Y / math.min(q.Z, -1)) / h)
					need = math.max(need, q.Z - p.Z + (q.Y - p.Y - p.Y / p.Z * (q.Z - p.Z)) / (1.5 * fill * h))
				end
				local seen = p.Z < 0 and math.abs(p.Y / p.Z) < 0.6 * h
				if huge and seen then
					f.pullTo = far * math.clamp(need * f.pull / -p.Z / far, 1, 1.5)
				end
				local wide = math.max(box.X, 0.8 * box.Z) / math.max(-p.Z, 1) / h
				local least = if n == f.cardShot then math.clamp(math.max(high / 0.34, wide / 0.42), 0.72, 1) else 1
				f.openTo = if seen then math.clamp(high / fill, least, 1.6) else 1
				local cut = f.dipShot ~= nil and f.dipShot ~= n -- after a cut the picture is already right
				if cut then
					f.open = f.openTo
				end
				h *= f.open
				f.dipTo = if seen then math.clamp(math.atan(p.Y / p.Z) - math.atan((stand - 0.5) * h), if huge then -0.2 else 0, 0.2) else 0
				if cut then
					f.dip = f.dipTo
				end
				f.dipShot = n
				cf *= CFrame.Angles(-f.dip, 0, 0)
				-- in the first picture its own move may carry it out at the top (a leap): the lens looks up after its head
				local s = pets[env.Pet]
				s.head = s.head or env.Pet:FindFirstChild("Head") or env.Pet:FindFirstChild("Body")
				local crown = s.head and cf:PointToObjectSpace(s.head.Position + V(0, 0.6 * s.head.Size.Y, 0))
				f.riseTo = if crown and seen and n == f.cardShot and not huge and not calm and crown.Z < 0 then math.clamp(math.atan(-crown.Y / crown.Z) - math.atan((if rar.Tier > 6 then 0.33 else 0.37) * h), 0, 0.4) else 0
				if cut then
					f.rise = f.riseTo
				end
				cf *= CFrame.Angles(f.rise, 0, 0)
				fov = math.deg(2 * math.atan(h / 2))
			end
			f.view, f.fov = cf, fov * (1 - f.punch - f.breath)
		elseif not f.said.view then
			f.said.view = true
			warn("[RevealFilm] " .. rarity .. " camera: " .. tostring(cf))
		end
		return f.view, f.fov
	end
	local conns: { RBXScriptConnection } = {}
	function f.close()
		f.closed = true
		cut()
		RunService:UnbindFromRenderStep(STEP)
		RunService:UnbindFromRenderStep(LENS)
		for _, c in conns do
			c:Disconnect()
		end
		if f.row then
			guard("row", f.row.Destroy)
		end
		guard("world Clean", world.Clean, env)
		RevealRamp.End(env)
		f.film:Stop()
		SizeBeat.Stop()
		for m, s in pets do -- the hidden ones have no folder to be cleared with
			if not m.Parent then
				pcall(function() -- one that is destroyed already takes no parent
					m.Parent = s.home
				end)
			end
		end
		pvc.SpawnRevealPets({}, SPACE)
		C.Destroy()
		if D then
			D.Destroy()
		end
		RevealStage.End()
		set.Destroy()
		LightingFx.Restore(light, 0)
		ui("ClearFilm")
		if f.veil > 0 then
			ui("Veil", 0)
		end
		if STUDIO then
			Players.LocalPlayer:SetAttribute("RevealFilmShot", nil)
		end
	end

	f.drive = drive
	look()
	ui("Veil", 1, f.veilColor, f.storm)
	RunService:BindToRenderStep(STEP, Enum.RenderPriority.Camera.Value - 2, step)
	-- the lens is the film's alone: the cards' own camera hits (Impact) stop at 40 degrees, a face lens is 16
	RunService:BindToRenderStep(LENS, Enum.RenderPriority.Camera.Value + 2, function()
		local cam = workspace.CurrentCamera
		if cam and not f.away then
			cam.FieldOfView = f.fov
		end
	end)
	table.insert(conns, RunService.PreSimulation:Connect(function(dt: number)
		if D then
			D.Pose(dt * (f.speed or 1))
		end
	end))
	table.insert(conns, RevealUI.SkipPressed:Connect(skip))
	task.delay(1, function()
		if not f.closed and not f.skipped and not f.row and not f.counting and not low then -- (that one is over before he has read it)
			ui("TapSkips", true)
		end
	end)
	local limit = os.clock() + 120 -- no film is half as long: one that breaks must not keep him
	while not f.done and not f.closed and os.clock() < limit do
		task.wait()
	end
	ui("TapSkips", false)
	if not f.closed then
		if f.row then
			f.row.MakeRoom()
		end
		PenOffer.Ask({ Pets = all or { data }, Low = f.row and 0.5, Auto = p.Auto, Alive = function(): boolean
			return not f.closed
		end })
	end
	handle.Since = os.clock()
	function handle.Leave()
		if f.closed or f.leave then
			return
		end
		SizeBeat.Stop()
		ui("ClearFilm")
		ui("FilmSpot", true)
		local own = f.take()
		f.leave = guard("GreetWays", need(Pets, "GreetWays").New, { Env = own, D = D, Pvc = pvc, Pet = env.Pet, At = pets[env.Pet].at, Size = boxOf(env.Pet),
			Row = f.row and guard("row", f.row.Leave), View = f.view, Fov = f.fov, Calm = calm })
		if f.leave then
			f.film.View = f.leave.View
		end
	end
	if STUDIO and f.done then
		print(string.format("[RevealFilm] %s %s%s: knocks %.2f + world %.2f = %.2f s of film, %.2f s by the clock; %s", rarity, if p.Only then "only" elseif low then "low" elseif short then "short" else "whole",
			if f.skipped then " (skipped)" else "", f.rampLength, f.film.Length, f.rampLength + f.film.Length, f.clock, table.concat(f.log, " "))
			.. (if #tops > 0 then string.format("; grown %.2f times: camera %.2f times as far, lens open to %.2f, tilt %.1f", size.Scale, f.pull, f.open, -math.deg(f.dip)) else ""))
	end
	-- a caller that never closes it must not leave the game under the film's sky
	task.delay(60, handle.Close)
	return handle
end

-- Studio only: see STUDIO SEAM above. Anything that is not a pet's JSON ends a film that runs
local ONE_IN = { 2, 5, 14, 62, 420, 3100, 18000, 95000, 410000, 1.6e6, 7.2e6, 3.4e7, 1e9, 3e9, 1e10 }
function RevealFilm.Seam()
	if not STUDIO then
		return
	end
	local lp = Players.LocalPlayer
	local run, calm = 0, nil :: boolean? -- calm: the player's own Reduce Shakes while a test has set another
	lp:GetAttributeChangedSignal("QARevealFilm"):Connect(function()
		run += 1
		local mine = run
		local State, camera, Cut = need(Client, "ClientState"), need(Client, "CameraController"), need(Client, "CutsceneClient")
		local function over()
			RevealFilm.Close()
			FXKit.SetLow(FXKit.low())
			camera.SetMode("Default")
			Cut.SetHud(true)
			State.SetFlightState("Hub")
			lp:SetAttribute("RevealFilmState", "")
			if calm ~= nil then
				State.Settings.ReducedMotion, calm = calm, nil
				State.Signals.SettingsChanged:Fire(State.Settings)
			end
		end
		local ok, q = pcall(function()
			return HttpService:JSONDecode(lp:GetAttribute("QARevealFilm") :: any)
		end)
		if not ok or type(q) ~= "table" then
			over()
			return
		end
		if q.Calm ~= nil then -- the tool's own commands run beside the game's modules and cannot reach its settings
			calm = if calm == nil then State.Settings.ReducedMotion == true else calm
			State.Settings.ReducedMotion = q.Calm == true
			State.Signals.SettingsChanged:Fire(State.Settings)
		end
		if q.Fast ~= nil then
			FilmSpeed.Set(q.Fast == true)
		end
		FXKit.SetLow(FXKit.low())
		if q.Phone then
			FXKit.DeviceScale = math.min(FXKit.DeviceScale, 0.7)
		end
		local all = {}
		for i, o in { q, table.unpack(q.All or {}) } do
			local size = o.Size or "Normal"
			local species = o.SpeciesId -- else the first of that rarity
			for _, def in PetsConfig.List do
				if not species and def.Rarity == o.Rarity then
					species = def.Id
				end
			end
			all[i] = { Uid = "qa", SpeciesId = species, Rarity = o.Rarity, SizeTier = size, Scale = PetsConfig.Sizes[size].Scale, MutMod = o.Mut or "None",
				Zone = q.Caught, OneIn = if o.OneIn == 0 then nil else o.OneIn or ONE_IN[(PetsConfig.Rarities[o.Rarity] or PetsConfig.Rarities.Common).Tier], IsNew = not o.Short }
		end
		State.SetFlightState("Revealing")
		Cut.SetHud(false)
		RevealFilm.Prepare(all[1].SpeciesId, q.Rarity, q.Caught)
		lp:SetAttribute("RevealFilmState", "prepare")
		task.wait(q.Wait or 1.5)
		if mine ~= run then
			return
		end
		lp:SetAttribute("RevealFilmState", "play")
		RevealFilm.Play({ Pet = all[1], All = all, Only = q.Only, First = not q.Short, God = q.God, Take = { N = q.N, Exit = q.Exit, End = q.End, Zone = q.Zone, Way = q.Way, Hush = q.Hush, Last = q.Last } })
		if mine ~= run then
			return
		end
		lp:SetAttribute("RevealFilmState", "done")
		task.wait(q.Hold or 1)
		if mine == run then
			over()
		end
	end)
end

return RevealFilm
