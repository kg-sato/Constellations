--!nocheck
-- Cine/OpeningFilm (2026-12-22, docs/FILM_PLAN.md row 11): the first join, 21 s, once in an account's life. One flight, and he is in
-- every picture of it. The lens comes down over the hills to him before the launch pad; his wings open, he coils and leaps, out
-- through the pad's hoops into a cloud; through the great arch of the Rainbow Cloudlands over their sea of cloud; into the dark,
-- where a strike of lightning just misses him and he drops under it with folded wings; slow and without a sound past the huge
-- moon; his wing sweeps over the lens and he climbs past the burning mountain as it breaks open behind him; then out among the
-- stars, where the whole sky turns. He dives, the dive falls out of the clouds over Breeze Valley, the hub under him, and ends
-- at his face; the lens swings in behind him, and the player has the stick.
-- The way and the lens are OpeningRoute's keys: one unbroken line, shown by one place after the other. The place, its sky and its
-- light change behind the clouds that close over the whole screen (UI/CloudCover) or behind his wing, never by a flash. The flyer in the pictures
-- is a double (FlightDouble): the real character stands in the hub until its run begins at DROP.
-- FlightClient plays the film instead of asking for the intro flight at once: the film asks for it itself (Ask, server rules
-- unchanged) and holds the answer until he is in the air (HoldsRun). Tour() is the look round the hub after his first flight.
local ContentProvider = game:GetService("ContentProvider")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local CloudWall = require(script.Parent:WaitForChild("CloudWall"))
local FlightDouble = require(script.Parent:WaitForChild("FlightDouble"))
local Route = require(script.Parent:WaitForChild("OpeningRoute"))
require(script.Parent:WaitForChild("TakeoffFilm")) -- its poses: padCharge, skyShot, cloudPunch
local Client = script.Parent.Parent
local Flight = Client:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local WingRig = require(Flight:WaitForChild("WingRig"))
local EventSky = require(Flight:WaitForChild("EventSky"))
local SkyMotion = require(Flight:WaitForChild("SkyMotion"))
local WorldConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WorldConfig"))
local PreRoll = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("PreRoll"))
local HubAmbience = require(Flight:WaitForChild("HubAmbience"))
local CloudCover = require(Client:WaitForChild("UI"):WaitForChild("CloudCover"))

local OpeningFilm = {}

local LEAP = 1.9 -- scene second his feet leave the ground
local STRIKE = 6.75 -- the lightning
local WIPE = 10.5 -- his wing over the lens; smoke hangs behind him until the new sky is there, for a sky's change shows a third of a second late
local LAVA = 11.3 -- the mountain breaks open
local TURN = { 13, 15.6, 30 } -- the stars' sky turns from .. to, degrees
local DROP = Route.Places[#Route.Places].At -- out of the last cloud; from here on his run is under way
local MEET = 16.2 -- the double has flown to the real character's place and gives way to it
local FALL, FACE, OUT = 1.15, 0.95, 1.75 -- from DROP to his face, at his face, round to the flight camera
local LOOK = DROP + FALL
local LENGTH = LOOK + FACE + OUT
-- exposure taken off each section's own light: three seconds are too short to get used to its glare
local DIM = { [1] = -0.45, [2] = -0.35, [3] = 0, [5] = -0.12, [7] = -0.45, [12] = -0.12 }
local GLOW = 0.12
local ASK = 9 -- the intro flight is asked for here: FlightServer lands it 20.7 s after its answer at the latest
local DRIFT = 8
local STILLS = { { 0, 1.2 }, { 1.7, 4.6 }, { 3.4, 9.3 } } -- Reduced Motion: from this second on the flight stands at that one
local WHITE = Color3.new(1, 1, 1)
local V = Vector3.new
local MOON, MOUTH = V(-415, 1028, -2678), V(375, 1741.5, -4454.5) -- the middle of the great moon; the volcano's mouth
local D = math.rad(1)
-- arms wide to the stars, hanging almost upright
BodyPose.POSES.starAwe = { Waist = V(12 * D, 0, 0), Neck = V(26 * D, 0, 0), LArm = V(22 * D, 0, -84 * D), RArm = V(22 * D, 0, 84 * D), LElbow = V(14 * D, 0, 0), RElbow = V(14 * D, 0, 0),
	LLeg = V(-8 * D, 0, -7 * D), RLeg = V(16 * D, 0, 7 * D), LKnee = V(-12 * D, 0, 0), RKnee = V(-40 * D, 0, 0) }

BodyPose.POSES.openEnd = {} -- his last seconds before the lens, mixed anew every frame

local function smooth(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end

------------------------------------------------------------------------------------------------ the way

local function track(keys)
	local at, p = {}, {}
	for i, k in keys do
		at[i], p[i] = k[1], k[2]
	end
	return FlightFilm.Path(p, at)
end
local way, eyeOff, lookOff, lensAt, bodyAt = track(Route.Way), track(Route.Eye), track(Route.Look), track(Route.Lens), track(Route.Body)
local PLACE = {} -- from the flight's own space to the game's
for i, p in Route.Places do
	PLACE[i] = CFrame.new(p.Shift) * CFrame.Angles(0, math.rad(p.Yaw), 0)
end
local function placeAt(t)
	local i = #PLACE
	while i > 1 and t < Route.Places[i].At do
		i -= 1
	end
	return i
end
local function heading(t)
	local d = way(t + 0.03) - way(t - 0.03)
	return if d.Magnitude > 0.05 then d.Unit else V(0, 0, -1)
end

------------------------------------------------------------------------------------------------ behind the loading screen

-- the places stream in and their skies load while the loading screen, or the wall of clouds it ends in, still covers the hub
local function covered()
	local gui = Players.LocalPlayer.PlayerGui:FindFirstChild("LoadingScreen")
	return (gui ~= nil and gui:FindFirstChild("Root") ~= nil or CloudCover.Covered()) and not FlightFilm.Now()
end
local prepared = false
function OpeningFilm.Prepare()
	if covered() or not prepared then
		FlightDouble.Ready() -- again whenever the character or its clothes have come in since
	end
	if prepared then
		return
	end
	prepared = true
	CloudWall.Build()
	local skies = {}
	for i = 2, #PLACE - 1 do
		EventSky.SetSection(Route.Places[i].Zone, true)
		local s = Lighting:FindFirstChildOfClass("Sky")
		if s then
			table.insert(skies, s:Clone())
		end
	end
	EventSky.SetSection(nil, true)
	task.spawn(function()
		for _, s in skies do -- in the order they are needed
			pcall(ContentProvider.PreloadAsync, ContentProvider, { s })
		end
		for _, z in { 7, 12, 5, 3, 2 } do -- a sky's first time in the picture shows it up to 0.4 s late: that happens here, unseen, the ones without a cloud before them first
			if covered() then
				EventSky.SetSection(z, true)
				task.wait(0.45)
			end
		end
		if not FlightFilm.Now() then
			EventSky.SetSection(nil, true)
		end
	end)
	for i, p in Route.Places do
		task.spawn(function()
			local to = if Route.Places[i + 1] then Route.Places[i + 1].At else LOOK
			for _, x in { 0.35, 0.85 } do
				pcall(function()
					Players.LocalPlayer:RequestStreamAroundAsync(PLACE[i] * way(p.At + (to - p.At) * x), 8)
				end)
			end
		end)
	end
end

-- FlightClient calls this a few times a second in the hub while the intro flight is still to come. false = not yet; true = the
-- film has started, or it will not: FlightClient then asks for the flight itself, as before.
local LATE = 32 -- seconds after the save came: FlightServer gives the intro up after 45, and the film asks at ASK
local since = nil
function OpeningFilm.Try(ask)
	local lp = Players.LocalPlayer
	OpeningFilm.Prepare()
	if PreRoll.Playing(lp) then -- Roblox's ad hides the game: both clocks start after it
		return false
	end
	since = since or os.clock()
	if os.clock() - since > LATE then
		return true
	end
	if lp:GetAttribute("LoadingReady") ~= true and lp.PlayerGui:FindFirstChild("LoadingScreen") then
		return false
	end
	-- on this client only: the loading screen stays white while this says that the flight has not begun
	lp:SetAttribute("IntroPending", false)
	local gui = lp.PlayerGui:FindFirstChild("LoadingScreen")
	if gui and gui:FindFirstChild("Root") then
		return false -- its white still covers everything
	end
	if not FlightFilm.Run("OpeningFilm", { Ask = ask }) then
		lp:SetAttribute("IntroPending", true)
	end
	return true
end

------------------------------------------------------------------------------------------------ what happens on the way

local function light(z, seconds)
	FlightFilm.Day(z, seconds, DIM[math.max(z, 1)], GLOW)
end

local function effects()
	local T, R, C = FXKit.T, FXKit.recipe, Color3.fromRGB
	local Shape = Enum.ParticleEmitterShape
	local function fx(tex, n, size, life, speed, color, more)
		if not tex then
			return nil
		end
		local spec = { tex = tex, life = NumberRange.new(life * 0.6, life), size = FXKit.seq(size, 0.3), alpha = FXKit.fade(0, 0.1, 0.65), color = color, speed = NumberRange.new(speed * 0.4, speed), drag = 1, spread = Vector2.new(180, 180), shape = Shape.Box }
		for k, v in more or {} do
			spec[k] = v
		end
		return { n = n, spec = spec }
	end
	FlightFilm.GroundRing("OpenLeap", 7, true)
	-- petals and sparks shaken off the great arch as he goes through
	FlightFilm.Fx("OpenArch", FXKit.layers(fx(T.petal, 30, { 2.4, 2.6, 1.4 }, 2.2, 46, FXKit.cs(C(255, 120, 190), C(130, 200, 255)), { light = 0.1, spin = NumberRange.new(-200, 200) }),
		fx(T.twinkle, 26, { 0.6, 4.4, 0.4 }, 1.8, 40, FXKit.cs(WHITE, C(255, 190, 235)), { book = "loop" }))).part.Size = V(90, 70, 14)
	-- what the strike leaves in the air
	FlightFilm.Fx("OpenStrike", FXKit.layers(fx(T.lightning, 7, { 5, 9, 4 }, 0.4, 14, FXKit.cs(WHITE, C(120, 225, 255)), { book = "loop" }), R.embers(18, 70), fx(T.line, 12, { 3, 5, 1 }, 0.35, 150, FXKit.cs(WHITE, C(150, 225, 255)),
		{ orient = Enum.ParticleOrientation.VelocityParallel, rot = NumberRange.new(90) }))).part.Size = V(4, 60, 4)
	-- what is left of it runs over him and his wings until he is through the wall
	FlightFilm.Fx("OpenCharge", FXKit.layers(fx(T.lightning, 2, { 2.6, 4, 2 }, 0.22, 0, FXKit.cs(WHITE, C(120, 225, 255)), { book = "random", fps = NumberRange.new(20, 30), locked = true, zoff = 1.5 }))).part.Size = V(7, 4, 3)
	-- motes hanging in the silence
	FlightFilm.Fx("OpenMotes", FXKit.layers(fx(T.twinkle, 12, { 0.2, 1.3, 0.2 }, 2.4, 3, FXKit.cs(WHITE, C(190, 214, 255)), { book = "loop" }))).part.Size = V(70, 44, 70)
	-- the mountain: fire and rock thrown up out of its mouth, black smoke after it
	local up = { spread = Vector2.new(20, 20), accel = V(0, -70, 0), drag = 0.35 }
	local function flung(more)
		local k = table.clone(up)
		for a, b in more do
			k[a] = b
		end
		return k
	end
	FlightFilm.Fx("OpenLava", FXKit.layers(
		fx(T.flame, 16, { 34, 58, 16 }, 1.5, 170, FXKit.cs(C(255, 232, 150), C(255, 96, 30)), flung({ book = "loop" })),
		fx(T.cubes, 30, { 9, 8, 4 }, 2.4, 260, FXKit.cs(C(255, 214, 110), C(255, 92, 30), C(96, 40, 36)), flung({ book = "pick", grid = 2, spin = NumberRange.new(-220, 220), light = 0.8 })),
		fx(T.ember, 44, { 5, 6, 1 }, 2.2, 290, FXKit.cs(C(255, 240, 160), C(255, 90, 30)), flung({ spread = Vector2.new(32, 32) })),
		fx(T.smoke, 12, { 30, 74, 110 }, 2.6, 110, FXKit.cs(C(92, 56, 58), C(48, 34, 42)), flung({ book = "once", light = 0, influence = 0.6, accel = V(0, 14, 0), alpha = FXKit.fade(0.25, 0.2, 0.5) })))).part.Size = V(60, 1, 60)
	FlightFilm.Fx("OpenEmbers", FXKit.layers(fx(T.ember, 16, { 0.5, 0.7, 0.2 }, 1.6, 16, FXKit.cs(C(255, 230, 150), C(255, 110, 40)), { accel = V(0, 16, 0) }))).part.Size = V(44, 34, 44)
	FlightFilm.Fx("OpenStars", FXKit.layers(fx(T.twinkle, 18, { 0.4, 2.6, 0.3 }, 2.2, 5, FXKit.cs(WHITE, C(255, 224, 160)), { book = "loop" }), fx(T.star4, 5, { 0.6, 3.4, 0.4 }, 1.8, 3, FXKit.cs(WHITE, C(160, 230, 255))))).part.Size = V(80, 50, 60)
end

-- the seas of cloud under two of the places: { [zone] = { { part, cf } } }
local function floors()
	local all = {}
	for z, list in Route.Floors do
		all[z] = {}
		for _, f in list do
			local cf = CFrame.new(f[2]) * CFrame.Angles(math.rad(f[5]), 0, 0) * CFrame.Angles(0, math.rad(f[4]), 0)
			local p = FlightFilm.Cloud(f[1], f[3], cf, f[6])
			if p then
				p.Parent = nil -- until its place is in the picture
				table.insert(all[z], { p, cf })
			end
		end
	end
	return all
end

-- The wing over the lens: his own upper left wing once more, five times as large and its front to the lens. It sweeps past in a
-- tenth of a second, in from the right and out to the left, 7.5 studs from the lens so that its feathers stay feathers.
local WING = 5
local function bigWing(model)
	local list = {}
	local wings = model:FindFirstChild("ConstellationWings")
	for _, p in if wings then wings:GetDescendants() else {} do
		if p:IsA("BasePart") and p:GetAttribute("Side") == -1 and p:GetAttribute("Layer") == "Top" and p:GetAttribute("Seg") then
			local big = p:Clone()
			big:ClearAllChildren()
			WingRig.Copy(big, p)
			big.Anchored, big.CastShadow, big.Size = true, false, p.Size * WING
			table.insert(list, { p, big })
		end
	end
	return list
end
local function sweep(list, t, body, eye, look)
	local d = t - WIPE
	local on = math.abs(d) < 0.09 and #list > 0
	local mid = Vector3.zero
	for _, w in list do
		w[2].Parent = if on then FlightFilm.Room() else nil
		mid += body:PointToObjectSpace(w[1].Position) / #list
	end
	if on then
		local u = smooth((math.abs(d) - 0.02) / 0.07) * (if d < 0 then 1 else -1)
		local at = CFrame.lookAt(eye, look) * CFrame.new(52 * u - 1, 0, -7.5) * CFrame.Angles(0, math.pi, 0) * CFrame.Angles(0, 0, 0.45 - 0.6 * u)
		for _, w in list do
			local own = body:ToObjectSpace(w[1].CFrame)
			w[2].CFrame = at * CFrame.new((own.Position - mid) * WING) * own.Rotation
			WingRig.Copy(w[2], w[1])
		end
	end
end

------------------------------------------------------------------------------------------------ the film

-- o: { Ask = fn() sends the intro's LaunchRequest (called until the server answers), Tour = true for the look round the hub }
function OpeningFilm.Play(o)
	if o.Tour then
		return OpeningFilm.Tour(o)
	end
	OpeningFilm.Prepare()
	EventSky.SetSection(nil, true)
	local State = FlightFilm.State
	local calm = State.Settings.ReducedMotion == true
	local him = FlightDouble.Take()
	local start = FlightFilm.Root()
	if not (him and start) then
		return nil
	end
	State.FilmAlone = not calm or nil -- CorridorVFXClient: no star rings between the lens and his face
	SkyMotion.Still = true -- every painted sky stands where the pictures were set against it
	local film = nil
	local drop, look, length, ask, meet = DROP, LOOK, LENGTH, ASK, MEET
	if calm then -- three stills, then the air
		drop, look, length, ask, meet = 5, 5, 5 + OUT, 1, 5
	end
	effects()
	local seas, big = floors(), bigWing(him.Model)
	local from, charge = start.Position - way(LEAP), FlightFilm.Fx("OpenCharge").part

	local function clock()
		return film.T
	end
	local function head()
		local c = Players.LocalPlayer.Character
		local h = c and c:FindFirstChild("Head")
		return if h then h.Position else FlightFilm.Root().Position + V(0, 1.6, 0)
	end
	local function now() -- the flight's second
		if not calm then
			return film.T
		end
		local at = STILLS[1][2]
		for _, s in STILLS do
			at = if film.T >= s[1] then s[2] else at
		end
		return at
	end
	-- where he is, for the lens: the double's way, and from MEET on the real character's own
	local function anchor(t)
		local cf = PLACE[placeAt(t)]
		local p = cf * way(t)
		local r = if t > MEET then FlightFilm.Root() else nil
		return cf, if r then p:Lerp(r.Position, smooth((t - MEET) / 0.3)) else p
	end
	local function eye()
		local t = now()
		local cf, p = anchor(t)
		return p + cf:VectorToWorldSpace(eyeOff(t))
	end
	local function lookAt()
		local t = now()
		local cf, p = anchor(t)
		local at = p + cf:VectorToWorldSpace(lookOff(t))
		return if t > MEET then at:Lerp(head(), smooth((t - MEET) / 0.5)) else at
	end
	local function flyer(t)
		local cf = PLACE[placeAt(t)]
		local turn = heading(t - 0.12):Cross(heading(t + 0.12)).Y
		local b = bodyAt(t)
		local p = cf * way(t)
		if t < 2.6 then
			p += from * (1 - smooth((t - LEAP) / 0.6)) -- he may not stand to the stud where the flight begins
		end
		return FlightDouble.Flyer(p, cf:VectorToWorldSpace(heading(t)), math.clamp(turn * 1.4, -1, 1) + math.rad(b.Y), b.X)
	end

	local shots, cues = {}, {}
	local function cue(c)
		table.insert(cues, c)
	end
	local function sfx(at, key, opts)
		table.insert(cues, { At = at, Sfx = key, Opts = opts })
	end
	local function act(at, fn)
		table.insert(cues, { At = at, Do = fn })
	end
	local function where(t, on) -- his way's point `on` seconds after t, in the place t shows
		return PLACE[placeAt(t)] * way(t + (on or 0))
	end

	local faceEye, faceLook = FlightFilm.FaceToChase(clock, look + (if calm then 0 else FACE), length, look)
	if calm then
		for _, s in STILLS do
			table.insert(shots, { At = s[1], Cam = eye, Look = lookAt, Mm = lensAt(s[2]).X })
			act(s[1], function()
				local z = Route.Places[placeAt(s[2])].Zone
				EventSky.SetSection(if z > 1 then z else nil, true)
				light(if z > 1 then z else 0, 0)
			end)
		end
		act(STILLS[2][1], function() -- the pose the film has at that second
			him.Act("flight", 0.01)
			him.Wings("open", true)
		end)
		act(STILLS[3][1], function() him.Act("horizonAwe", 0.01) end)
		table.insert(shots, { At = drop, Cam = function() return (FlightFilm.Chase()) end, Look = function() return select(2, FlightFilm.Chase()) end, Mm = 17.1 })
	else
		for i, p in Route.Places do -- one unbroken shot: an entry a place, so that the log gives each place's seconds
			table.insert(shots, { At = p.At, Cam = eye, Look = lookAt, Hand = 0.1, Ease = "Linear" })
			local join = nil
			for _, j in Route.Joins do
				join = if j.Swap == p.At and j.Swap ~= WIPE then j else join
			end
			if i > 1 and i < #Route.Places then
				act(p.At, function()
					light(p.Zone, 0)
					EventSky.SetSection(p.Zone, true)
				end)
			end
			if join then -- through the clouds: they sound as they do everywhere (CloudCover.Close, Open)
				local s = join.To - join.From
				sfx(join.From, "WhooshBig", { Land = 0.75 * s, Volume = 0.4 })
				sfx(join.From + 0.72 * s, "CloudHit", { Volume = 0.45 })
				sfx(join.Open, "WhooshBy", { Land = 0.3, Volume = 0.55 })
				sfx(join.Open, "FeatherFlutter", { Volume = 0.35 })
			end
		end
		table.insert(shots, { At = look, Cam = faceEye, Look = faceLook, Mm = { 44, 14.3 }, Ease = "In" })
	end

	-- his run starts behind the last cloud: from here the flight flies the real character, at the film's pace
	cue({ At = drop, Keep = true, Do = function()
		FlightFilm.Sky()
		EventSky.SetSection(nil, true)
		FlightFilm.BeginRun()
	end })
	act(drop + 0.03, function() light(1, 0) end) -- after the run has asked for its own
	cue({ At = length - 0.9, Keep = true, Do = function() FlightFilm.Day(1, 0.8) end })
	act(0.02, function() light(0, 0) end)
	sfx(0.02, "CueEpic", { FadeIn = 0.8 })
	if not calm then
		-- the hub: he pulls his fists in, his wings open, he coils and leaps
		sfx(0.4, "WhooshLow")
		sfx(0.9, "RiserShort", { Land = LEAP - 0.9, Volume = 0.6 })
		act(0.15, function() him.Act("fistPull") end)
		act(1.3, function() him.Wings("open") end)
		sfx(1.3, "WingUnfurl", { Volume = 0.7 })
		act(1.42, function() him.Act("padCharge", 0.36) end)
		act(LEAP - 0.03, function()
			him.Act("skyShot", 0.12)
			him.Wings("beat")
		end)
		act(LEAP, function()
			local at = where(LEAP)
			FlightFilm.Emit("OpenLeap", CFrame.new(at.X, WorldConfig.Hub.TopY + 0.6, at.Z), nil, 1)
			FlightFilm.Lines(0.8, WHITE)
		end)
		sfx(LEAP, "LaunchThump")
		sfx(LEAP, "LaunchWhoosh")
		cue({ At = LEAP, Shake = { 1.1, 0.35 } })
		for i, x in { 2.52, 2.62, 2.72 } do -- the pad's three hoops
			sfx(x, "RingBody", { Volume = 0.5, Pitch = 0.9 + 0.12 * i })
		end
		act(2.5, function() him.Act("flight", 0.4) end)
		-- the cloudlands: an open glide, through the arch, and into the dark with the wings laid back
		sfx(3.4, "HarpGliss", { Volume = 0.7 })
		sfx(3.6, "GlideWind", { For = 2, FadeOut = 1 })
		sfx(3.9, "WingFlapBig", { Volume = 0.6 })
		act(4.85, function()
			him.Act("joy", 0.25)
			him.Wings("open")
		end)
		act(5.12, function()
			local at = where(5.2)
			FlightFilm.Emit("OpenArch", CFrame.new(at + V(0, 6, -6)), nil, 1)
		end)
		sfx(5.12, "SparkleRise", { Volume = 0.7 })
		sfx(5.16, "WhooshBy")
		act(5.36, function()
			him.Act("flight", 0.2)
			him.Wings("fold")
		end)
		-- the storm: it flickers inside the cloud; the strike; he drops under it
		for i, x in { 5.34, 5.5, 6.32 } do
			act(x, function() FXKit.pulse(where(x, if x < 6 then 5.84 - x else 0.2) + V(18 - 12 * i, 4, 6), Color3.fromRGB(150, 190, 255), 60, 0.16) end)
			sfx(x, "CloudCrackle", { Volume = 0.6, Pitch = 0.9 + 0.1 * i })
		end
		sfx(5.7, "StormGust", { Volume = 0.6 })
		act(5.95, function() him.Wings("beat") end)
		act(STRIKE - 0.05, function()
			him.Act("brace2", 0.1)
			him.Wings("fold")
			him.Tremble(1)
		end)
		act(STRIKE, function()
			local cf = PLACE[placeAt(STRIKE)]
			local ahead = cf:VectorToWorldSpace(heading(STRIKE))
			local at = where(STRIKE) + ahead * 10 + ahead:Cross(Vector3.yAxis).Unit * 9
			for _, down in { false, true } do
				FlightFilm.Bolt(at, Color3.fromRGB(120, 215, 255), 2.2, down, 5)
			end
			FlightFilm.Emit("OpenStrike", CFrame.new(at), nil, 1)
			FXKit.pulse(at, Color3.fromRGB(170, 215, 255), 60, 0.5)
			FXKit.kick(0.3, 0.2, Color3.fromRGB(190, 220, 255))
		end)
		for i = 0, 8 do
			act(STRIKE + 0.04 + 0.13 * i, function() FlightFilm.Emit("OpenCharge", him.Root.CFrame, nil, 1) end)
		end
		sfx(STRIKE - 0.15, "Hush", { For = 0.3 })
		sfx(STRIKE, "HitThunder1")
		cue({ At = STRIKE, Shake = { 1.7, 0.45 } })
		act(STRIKE + 0.28, function()
			him.Tremble(0)
			him.Act("flight", 0.25)
		end)
		sfx(STRIKE + 0.15, "FallWind", { For = 1, FadeOut = 0.35 })
		-- the moon: the sound goes out, he hangs small before it
		sfx(7.86, "Hush", { For = 1.9, To = 0.12 })
		act(8, function() him.Wings("open") end)
		act(8.15, function()
			him.Act("horizonAwe", 0.7)
			him.Gaze(MOON)
		end)
		for i = 0, 3 do
			act(8.2 + 0.5 * i, function() FlightFilm.Emit("OpenMotes", CFrame.new(where(8.2 + 0.5 * i, 0.3)), nil, 1) end)
		end
		sfx(9, "BreathIn", { Volume = 0.6 })
		act(9.95, function()
			him.Gaze(nil)
			him.Act("flight", 0.35)
		end)
		-- the wing over the lens, and the burning mountain
		sfx(10.2, "WingFlapBig")
		sfx(10.3, "WhooshBig")
		act(10.62, function() him.Wings("beat") end)
		for i, x in { 10.54, 10.7, 10.84 } do -- fire inside the smoke behind him
			act(x, function() FXKit.pulse(where(x) - PLACE[placeAt(x)]:VectorToWorldSpace((eyeOff(x) - lookOff(x)).Unit) * 24 + V(16 * (i - 2), -12, 0), Color3.fromRGB(255, 120, 40), 60, 0.3) end)
		end
		for i = 0, 5 do
			act(10.65 + 0.35 * i, function() FlightFilm.Emit("OpenEmbers", CFrame.new(where(10.65 + 0.35 * i, 0.2)), nil, 1) end)
		end
		for i, x in { LAVA, LAVA + 0.28, LAVA + 0.75 } do
			act(x, function() FlightFilm.Emit("OpenLava", CFrame.new(MOUTH), nil, if i == 1 then 1 else 0.6) end)
		end
		act(LAVA, function() FXKit.pillar(CFrame.lookAt(MOUTH, MOUTH + V(0, 1, 0.01)), Color3.fromRGB(255, 140, 50), 210, 44, 1) end)
		sfx(LAVA - 0.15, "Hush", { For = 0.3 })
		sfx(LAVA, "HitCrater")
		sfx(LAVA, "HitBoom", { Volume = 0.7 })
		sfx(LAVA + 0.1, "RockDebris", { Volume = 0.6 })
		sfx(LAVA + 0.2, "FireWings", { Volume = 0.6 })
		cue({ At = LAVA, Shake = { 1.5, 0.7 } })
		act(12.05, function() him.Act("cloudPunch", 0.3) end)
		-- the stars: arms wide, the sky turns
		sfx(12.72, "CloudHit", { Volume = 0.5 })
		act(12.85, function()
			him.Act("starAwe", 0.7)
			him.Wings("open")
		end)
		act(12.82, function() FlightFilm.Sky({}) end) -- a sky of the film's own, to turn
		sfx(12.9, "ChoirSwell")
		sfx(13.3, "SparkleRise", { Volume = 0.5 })
		for i = 0, 2 do
			act(12.95 + 0.6 * i, function() FlightFilm.Emit("OpenStars", CFrame.new(where(12.95 + 0.6 * i, 0.4)), nil, 1) end)
		end
		-- and down
		act(14.95, function()
			him.Act("flight", 0.25)
			him.Wings("fold")
		end)
		sfx(14.9, "DiveWhoosh")
		sfx(drop + 0.1, "HitSub")
		sfx(drop + 0.12, "FallWind", { For = 0.8, FadeOut = 0.3 })
		act(drop + 0.24, function()
			him.Act("horizonAwe", 0.25)
			him.Wings("open")
		end)
		sfx(look - 0.25, "Hush", { For = 0.6, To = 0.1 })
		sfx(look, "ChoirHit")
		act(look + 0.05, function() him.Mark("stars", head) end)
		act(look + FACE - 0.1, function() State.CineWings = "launch" end)
		sfx(look + FACE, "WingFlapBig")
		sfx(look + FACE + 0.4, "WhooshBy")
		cue({ At = look + FACE + 0.35, Keep = true, Do = function() State.FilmAlone = nil end })
	end

	local turnAxis = V(0, math.sin(36 * D), -math.cos(36 * D)) -- to the middle of the painted wheel
	local function stepSky(t)
		local own = if t > 12.83 and t < drop then Lighting:FindFirstChildOfClass("Sky") else nil
		if own then
			local a = math.rad(TURN[3]) * smooth((t - TURN[1]) / (TURN[2] - TURN[1]))
			local x, y, z = CFrame.fromAxisAngle(turnAxis, -a):ToOrientation() -- the engine turns a sky the other way round: Y, X, Z about the world's axes
			own.SkyboxOrientation = -V(math.deg(x), math.deg(y), math.deg(z))
		end
	end
	local joins = Route.Joins
	if calm then -- its stills change behind the same clouds, which only fade there
		joins = {}
		for _, at in { STILLS[2][1], STILLS[3][1], drop } do
			table.insert(joins, { From = at - 0.4, To = at - 0.03, Swap = at, Open = at + 0.33, Gone = at + 0.75 })
		end
	end
	-- the clouds over the screen. Before the first of them they are the loading screen's, which tears them open: hands off
	local shut, asking = 0, 0
	local function stepClouds(t, dt)
		local a, j = 0, nil
		for _, k in joins do
			if k.Open and t >= k.From and t < k.Gone then
				a, j = math.min(1, (t - k.From) / (k.To - k.From), (k.Gone - t) / (k.Gone - k.Open)), k
			end
		end
		asking = if t < drop and FlightFilm.SkipWanted() then math.min(1, asking + dt / 0.3) else 0 -- a tap: they close, then the film jumps (Wait)
		a = math.max(a, asking)
		if a > 0 then
			CloudCover.Look(if j then (if t < j.Swap then j.Before else j.After) else nil, true)
			CloudCover.Set(a)
		elseif shut > 0.2 then -- jumped to the end
			task.spawn(CloudCover.Open, 0.6)
		elseif shut > 0 then
			CloudCover.Set(0)
		end
		shut = a
	end
	local function stepWall(t)
		for _, j in joins do
			if j.Behind and t >= j.From and t <= j.Punch + 0.75 then -- behind him as the lens sees him; he rises out of it, and it sinks away under him
				local f, s = (eyeOff(t) - lookOff(t)).Unit, math.max(0, t - j.Punch)
				local p = way(t) - f * (j.Behind + s * 150)
				local frame = CFrame.lookAt(p, p + f) * CFrame.new(0, -j.Sink * s * s, 0) -- down in its own plane: straight down, its top fell past the lens
				CloudWall.Tint(j.Color, j.Glow)
				CloudWall.Move(PLACE[placeAt(t)] * frame, t, (t - j.From) / (j.To - j.From), if t > j.Punch then t - j.Punch else nil, 0, 0, j.Fat)
				return
			end
		end
		CloudWall.Hide()
	end

	local awe = BodyPose.POSES.horizonAwe
	local asked, place = 0, 1
	local def = {
		Name = "Opening",
		HoldsRun = true,
		NoSigns = true,
		Still = true,
		Alone = true,
		Busy = "Opening",
		Double = him,
		Wait = { At = drop, Ready = function() return FlightFilm.Answered() and (asking == 0 or asking == 1) end },
		Skip = if calm then nil else look + FACE + 0.9,
		Free = length - 0.35,
		Film = { Least = 1.6, Length = length, Shots = shots, Cues = cues, Slow = if calm then nil else { { At = STRIKE + 0.02, Speed = 0.22, For = 0.4, In = 0.04, Out = 0.2 }, { At = look - 0.02, Speed = 0.35, For = 0.4, In = 0.08, Out = 0.25 } } },
		Pace = function(f)
			local r = State.Run
			local x = smooth((f.T - (length - 0.8)) / 0.8)
			return DRIFT + ((if r then r.MaxSpeed else DRIFT) - DRIFT) * x
		end,
	}
	def.Step = function(f, dt)
		local t, at = f.T, now()
		stepClouds(t, dt)
		if (t >= ask or FlightFilm.SkipWanted()) and not FlightFilm.Answered() and os.clock() - asked > 1.5 then
			asked = os.clock()
			o.Ask()
		end
		if t < meet then
			local i = placeAt(at)
			if i ~= place then
				place = i
				him.Cut()
			end
			local cf = flyer(at)
			local r = if State.Run and at > DROP then FlightFilm.Root() else nil
			if r then -- it comes to the real character's own place and bearing
				cf = cf:Lerp(r.CFrame, smooth((at - DROP - 0.3) / (MEET - DROP - 0.32)))
			end
			him.Put(cf, eye())
			if at > STRIKE and at < 8.2 then
				charge.CFrame = him.Root.CFrame
			end
		else
			him.Swap()
		end
		for z, list in seas do
			local on = Route.Places[placeAt(at)].Zone == z and t < drop
			for _, s in list do
				s[1].Parent = if on then FlightFilm.Room() else nil
				if on then
					s[1].CFrame = s[2] + V(5 * t, 0, 3 * t) -- the sea drifts
				end
			end
		end
		if not calm then
			-- the storm is as dark as his clothes: an edge of light stays on him until he is through the wall
			him.Rim((0.45 + 0.55 * smooth((t - STRIKE + 0.05) / 0.1)) * smooth((t - 5.6) / 0.3) * (1 - smooth((t - 7.92) / 0.4)))
			stepWall(t)
			stepSky(t)
			sweep(big, t, him.Root.CFrame, eye(), lookAt())
			if t < look then
				local s, m = shots[placeAt(t)], lensAt(t)
				s.Mm, s.Roll = m.X, m.Y
			end
		end
		if t >= drop then
			if State.CineWings == nil and t < look then
				State.CineWings = "hover"
			end
			awe.Neck = V((20 + 5 * math.sin(t * 1.6)) * D, math.sin((t - look) * 1.5) * 24 * D * (1 - smooth((t - look - 0.4) / 0.6)), 0)
			if t < look then
				FlightFilm.Lean("horizonAwe", 1)
			else -- whirled through seven skies: he holds his head and sways (his arms stood out still for two seconds, and one read as a salute)
				local mix = BodyPose.POSES.openEnd
				BodyPose.React("handsOnHead", t - look, awe, mix, calm)
				mix.Root = V(34 * D, 0, if calm then 0 else 8 * D * math.sin(5 * (t - look)))
				FlightFilm.Lean("openEnd", 1 - smooth((t - look - FACE - 0.2) / 0.5))
			end
		end
	end
	local function clear()
		SkyMotion.Still = false
		State.CineWings, State.FilmAlone = nil, nil
		if shut > 0 then -- cut off behind them
			task.spawn(CloudCover.Open, 0.6)
		end
		CloudCover.Look()
		CloudWall.Hide()
		CloudWall.Tint(WHITE)
		for _, list in seas do
			for _, s in list do
				s[1]:Destroy()
			end
		end
		for _, w in big do
			w[2]:Destroy()
		end
	end
	def.Done = function()
		clear()
		if not State.Run then -- it ended before he was in the air: the hub as it was
			EventSky.SetSection(nil, true)
			FlightFilm.Day(0, 0)
			if Players.LocalPlayer:GetAttribute("ActiveState") == "Hub" then
				Players.LocalPlayer:SetAttribute("IntroPending", true) -- FlightClient asks for the flight without a film
			end
		end
	end
	film = FlightFilm.Play(def)
	if not film then
		him.Destroy()
		clear()
	end
	return film
end

------------------------------------------------------------------------------------------------ the look round the hub

local SWING, PAD = 1.2, 7.55 -- seconds a stand holds what it opened; the second the pad fires at
local LONG = 8.55
local function thrown(x, hold) -- open with an overshoot, held, laid back
	if x <= 0 then
		return 0
	end
	local k = math.min(x / 0.55, 1)
	return (1 - (1 - k) * (1 - k) * math.cos(7 * k)) * (1 - smooth((x - hold) / 0.6))
end

local function stars(tex, n, size, speed, color, more)
	if not tex then
		return nil
	end
	local spec = { tex = tex, life = NumberRange.new(0.8, 1.5), size = FXKit.seq(size, 0.3), alpha = FXKit.fade(0, 0.05, 0.7), color = color, speed = NumberRange.new(speed * 0.5, speed), drag = 1.4,
		spread = Vector2.new(55, 55), accel = V(0, -14, 0), light = 0.2, spin = NumberRange.new(-160, 160) }
	for k, v in more or {} do
		spec[k] = v
	end
	return { n = n, spec = spec }
end

-- Right behind his first Homecoming, in the same low sun: one flight with one full turn, from behind him and back. The stand on
-- his pen's side opens as the lens comes by, then it runs with the pets that met him, through his pen's gate; the other stand opens, and
-- over his shoulder the pad fires its rings: the way to fly.
-- o: { Pets, Hidden } as HomecomingFilm hands them on; it returns nil when it does not play, and then they stay with it.
function OpeningFilm.Tour(o)
	local State = FlightFilm.State
	local Home = require(script.Parent:WaitForChild("HomecomingFilm"))
	local rootPart = FlightFilm.Root()
	local plot = Players.LocalPlayer:GetAttribute("AssignedPlotIndex")
	if State.Settings.ReducedMotion == true or not (rootPart and plot) then
		return nil
	end
	local pvc = FlightFilm.Get("PetVisualController")
	local T, R, C = FXKit.T, FXKit.recipe, Color3.fromRGB
	local film = nil
	local here, floor = rootPart.Position, WorldConfig.Hub.TopY
	local pen, pad = WorldConfig.PlotCFrame(plot), WorldConfig.Hub.LaunchPad
	local shop, gift = WorldConfig.StationCFrame("WingShop"), WorldConfig.StationCFrame("DailyChest")
	local s = if pen.X < 0 then -1 else 1
	local function side(x, y, z)
		return V(x * s, y, z)
	end
	local one, other = if s < 0 then gift else shop, if s < 0 then shop else gift -- the stand on his pen's side, and the one across
	local function by(stand, x, y, z) -- at a stand, x outward from the pad
		return V(stand.X + x * math.sign(stand.X), y, stand.Z + z)
	end
	local function P(x, y, z) -- in the pen's frame, y from the ground's zero
		local p = pen * V(x, 0, z)
		return V(p.X, y, p.Z)
	end
	local behind, him = here + V(0, 4.1, 12.23), here + V(0, 1.5, 0)
	local near = math.abs(pen.X) < 70 -- the four pens straight behind him: the lens turns over the middle of the hub
	local up = 0 -- how far the tallest of his pets stands over a common one: behind it in the pen the lens goes higher and further back
	for _, p in o.Pets or {} do
		up = math.max(up, select(2, p.model:GetBoundingBox()).Y - 7)
	end
	local function B(x, y, z) -- where the lens is there
		return P(x, y + 0.35 * up, z - 0.4 * up)
	end
	local keys = { -- second, where the lens is, what it looks at. Checked against the built hub for all eight pens
		{ 0, behind, him }, { 0.45, side(12, 18, -32), side(30, 8, -80) }, { 1.25, by(one, -14, 6.2, 21), by(one, -1, 8, -4) }, { 2.15, by(one, -6, 7.6, 18), by(one, 1, 8.4, -5) },
		{ 3, P(5, 7, -39.5), P(0, 2.5, -24) }, { 3.7, B(3.6, 5.2, -26.5), P(0, 2.8 + 0.6 * up, -11) }, { 4.35, B(2.4, 5, -20.5), P(0, 3 + 1.2 * up, -5) }, { 5, B(0.5, 5.6, -17.5), P(0, 3 + 0.6 * up, -4) }, -- behind the pets
		{ 5.9, if near then V(0, 17, -12) else side(6, 16, -40), if near then side(-60, 4, 0) else side(-50, 4, 0) },
		{ 6.6, by(other, -13, 6, 20), by(other, -1, 7.6, -4) }, { 7.45, by(other, -6, 7.4, 17), by(other, 1, 9, -5) },
		{ 8.05, side(-22, 8.5, -33), side(-24, 6.5, -75) }, { LONG, behind, him }, -- over his wings at the start, wide round them at the end
	}
	local times, eyes, turns, last = {}, {}, {}, 0
	for i, k in keys do
		local d = (k[3] - k[2]).Unit
		local yaw = math.atan2(d.X, -d.Z) * s
		while yaw < last - 0.6 do -- always on the same way round, once
			yaw += 2 * math.pi
		end
		last = yaw
		times[i], eyes[i], turns[i] = k[1], k[2], V(yaw, math.asin(d.Y), 0)
	end
	local eyeAt, turnAt = FlightFilm.Path(eyes, times), FlightFilm.Path(turns, times)
	local function eye()
		return eyeAt(film.T)
	end
	local function look()
		local a = turnAt(film.T)
		local yaw = a.X * s
		return eyeAt(film.T) + V(math.sin(yaw) * math.cos(a.Y), math.sin(a.Y), -math.cos(yaw) * math.cos(a.Y)) * 20
	end

	-- the wing shop's three wings for sale
	local folder = workspace:FindFirstChild("HubAmbience")
	local shown = {}
	for _, m in if folder and folder:FindFirstChild("WingDisplays") then folder.WingDisplays:GetChildren() else {} do
		if m:IsA("Model") then
			table.insert(shown, { m = m, rest = m:GetPivot() })
		end
	end
	local function showWings(t)
		for i, w in shown do
			if w.m.Parent then
				local x = t - 0.12 * i
				w.m:PivotTo(w.rest * CFrame.new(0, 1.5 * math.sin(math.pi * math.clamp(x / 0.8, 0, 1)), 0) * CFrame.Angles(0, 2 * math.pi * smooth(x / 1), 0))
			end
		end
	end

	-- the pets run home through the pen's gate, the lens right behind them, and turn round to it together
	local LANE, OFF, RUN = { 0, 4.2, -4.2, 8, -8 }, 2.2, 2 -- the second they set off for the gate, and how long they take
	local pets = o.Pets or {}
	local legs = 0
	local wide = math.max(0, (if pets[1] then pets[1].r else 0) - 2.5) -- a huge one needs more room
	local function runTo(p, to, want, face)
		if p.model.Parent then
			local dur = pvc.RevealWalkTo(p.model, to, 1, face)
			return pvc.RevealWalkTo(p.model, to, math.clamp(dur / want, 0.8, 3.4), face)
		end
		return 0
	end
	local function stepPets(t, dt)
		if legs == 0 then
			legs = 1
			for i, p in pets do
				pvc.SetRevealAir(p.model, false)
				runTo(p, P((LANE[i] or 0) * 0.4, floor, -24 - 2.5 * i), 3.1)
			end
		elseif legs == 1 and t > OFF then -- the lens is on the stand: they get a start, or they would reach the gate long after it
			legs = 2
			for i, p in pets do
				local x, want = LANE[i] or 0, RUN + 0.1 * i
				local from = P(x * 0.4, floor, -37 - (3 + wide) * (i - 1))
				local to = P(x + math.sign(x) * 0.6 * wide, floor, -3 - 4 * (i % 2) + (if i == 1 then wide else -1.2 * wide))
				if p.model.Parent then
					pvc.MoveRevealPet(p.model, CFrame.new(from))
					local short = math.min(1, 3.4 * want / math.max(0.1, pvc.RevealWalkTo(p.model, to))) -- short legs get a shorter way: the lens keeps behind it
					pvc.MoveRevealPet(p.model, CFrame.lookAt(to:Lerp(from, short), to))
				end
				task.delay(runTo(p, to, want, P(0, floor, -30)) / FlightFilm.Now().Rate, function() -- its way is stepped by the film's clock
					if p.model.Parent then
						pvc.SetRevealPose(p.model, "hop", 0.8)
					end
				end)
			end
		elseif legs == 2 and t > 5.9 then -- the lens has left them: the pen's own pets again
			legs = 3
			for _, p in pets do
				if p.model.Parent then
					pvc.RemoveRevealPet(p.model)
				end
			end
			FlightFilm.Hide(o.Hidden, false)
		end
		if legs < 3 and #pets > 0 then
			pvc.StepReveal(dt)
		end
	end

	local shopAt, giftAt = if s > 0 then 1.05 else 6.4, if s > 0 then 6.4 else 1.05
	FlightFilm.Fx("TourShop", FXKit.layers(stars(T.feather, 22, { 1.6, 1.8, 1 }, 24, FXKit.cs(C(255, 255, 255), C(150, 235, 255)), { life = NumberRange.new(1.2, 2.2), accel = V(0, -7, 0) }), R.twinkles(10)))
	FlightFilm.Fx("TourGift", FXKit.layers(stars(T.star5, 18, { 1, 1.1, 0.3 }, 34, FXKit.cs(C(255, 226, 110))), R.confetti(26, C(255, 120, 200), C(110, 215, 255), 30), R.twinkles(10)))
	FlightFilm.Fx("TourPen", FXKit.layers(stars(T.heart or T.star5, 7, { 0.7, 0.9, 0.3 }, 9, FXKit.cs(C(255, 130, 190)), { accel = V(0, 5, 0) }), R.twinkles(6))).part.Size = V(12, 1, 7)
	FlightFilm.Fx("TourPad", FXKit.layers(stars(T.feather, 7, { 1.4, 1.7, 0.9 }, 34, FXKit.cs(C(255, 255, 255), C(150, 235, 255)), { accel = V(0, -9, 0) }), stars(T.line, 18, { 1.6, 3, 0.6 }, 70, FXKit.cs(C(255, 255, 255), C(120, 225, 255)),
		{ life = NumberRange.new(0.4, 0.7), spread = Vector2.new(9, 9), accel = Vector3.zero, spin = NumberRange.new(0), rot = NumberRange.new(90), orient = Enum.ParticleOrientation.VelocityParallel, light = 0.7,
			shape = Enum.ParticleEmitterShape.Cylinder, style = Enum.ParticleEmitterShapeStyle.Surface }))).part.Size = V(26, 1, 26)
	local cues = {
		{ At = 0.1, Sfx = "WhooshLow" },
		{ At = shopAt, Do = function() FlightFilm.Emit("TourShop", shop * CFrame.new(0, 7.5, 5), nil, 1) end },
		{ At = shopAt, Sfx = "WingUnfurl" }, { At = shopAt + 0.2, Sfx = "HarpGliss", Opts = { Volume = 0.6 } }, { At = shopAt + 0.45, Sfx = "FeatherFlutter", Opts = { Volume = 0.6 } },
		{ At = giftAt, Do = function()
			local top = (gift * CFrame.new(0, 8, 1)).Position
			FlightFilm.Emit("TourGift", CFrame.new(top), nil, 1)
			FXKit.pillar(CFrame.lookAt(top, top + V(0, 1, 0.01)), C(255, 214, 110), 46, 6, 1.3)
			FXKit.pulse(top + V(0, 3, 3), C(120, 92, 40), 24, 1) -- a full gold burnt the grass white
		end },
		{ At = giftAt, Sfx = "HitMagic", Opts = { Volume = 0.7 } }, { At = giftAt + 0.15, Sfx = "SparkleRise", Opts = { Volume = 0.6 } },
		{ At = 2.45, Sfx = "WhooshBy" },
		{ At = 2.8, Sfx = "CrowdPets", Opts = { Volume = 0.7 } },
		{ At = 4.35, Sfx = "PetJoy" }, { At = 4.35, Do = function() FlightFilm.Emit("TourPen", CFrame.new(P(0, floor + 4 + wide, -6)), nil, 1) end },
		{ At = 5.1, Sfx = "WhooshLow" }, { At = 7.5, Sfx = "WhooshBy" },
		{ At = PAD - 0.5, Sfx = "WingUnfurl", Opts = { Volume = 0.7 } }, { At = PAD, Sfx = "LaunchWhoosh", Opts = { Volume = 0.6 } }, { At = PAD, Sfx = "HitMagic", Opts = { Volume = 0.6 } },
		{ At = LONG - 1.1, Do = function() Home.Noon(1.1) end },
	}
	for i = 0, 2 do
		table.insert(cues, { At = PAD + 0.17 * i, Do = function() FlightFilm.Emit("TourPad", CFrame.new(pad.X, floor + 2 + 3.5 * i, pad.Z), C(120, 225, 255), 1 - 0.16 * i) end })
	end

	local shot = { At = 0, Cam = eye, Look = look, Mm = 17.1, Hand = 0.12, Ease = "Linear" }
	film = FlightFilm.Play({
		Name = "Hub tour",
		Mode = "Default",
		Hold = true,
		Still = true,
		Alone = true,
		NoSigns = true,
		Busy = "HubTour",
		Skip = LONG - 0.02,
		Film = { Length = LONG, Shots = { shot }, Cues = cues },
		Step = function(f, dt)
			local t = f.T
			shot.Mm = 17.1 + 1.9 * smooth(t / 0.8) * (1 - smooth(t - LONG + 1)) -- both ends are the player's own camera
			local act = HubAmbience.Act
			act.HubWingStand, act.Lid = 46 * thrown(t - shopAt, SWING), thrown(t - giftAt, SWING)
			act.HubGiftStand, act.HubLaunchPad = 24 * act.Lid, -26 * thrown(t - PAD + 0.4, 0.7)
			showWings(t - shopAt)
			stepPets(t, dt)
			if legs < 3 then
				FlightFilm.Hide(o.Hidden, true)
			end
		end,
		Done = function(why)
			table.clear(HubAmbience.Act)
			for _, w in shown do
				if w.m.Parent then
					w.m:PivotTo(w.rest)
				end
			end
			for _, p in pets do
				if p.model.Parent then
					pvc.RemoveRevealPet(p.model)
				end
			end
			FlightFilm.Hide(o.Hidden, false)
			Home.Noon(if why == "End" then 0.2 else 0.5)
		end,
	})
	if film then
		Home.Evening(0)
	end
	return film
end

return OpeningFilm
