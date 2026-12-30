--!nocheck
-- Cine/HorizonFilm (2026-12-26, owner: "also reduce the cutscene when you enter a new zone for the first time even more, 3 sec max, remake it
-- instead of speeding that one up, no need to intro the whole thing just indicate a new zone was reached"): a section flown into for the first
-- time. One short moment of 2.6 seconds for all of them, and he never stops flying: the real character goes on at his own speed.
--   to 0.3 s   the gate bursts: a slow beat, a ring of the section's blocks flies out past the lens, one hit
--   to 1.7 s   the lens has swung out behind his shoulder: the new section lies before it, he turns round to it with one proud move, and the name flies in
--              under "New Zone!" (UI/CineUI ZoneTitle)
--   to 2.6 s   the lens whips back behind him, he flies through the name, and the section and the controls are his
-- What makes the sections different is a row each in LANDS (its blocks, its sparks, its hit, its colours), and WAYS and MOVES, which
-- take turns: four ways of the lens, three moves of his. The lens stays close to his line and goes through the gate only by its opening.
-- It comes once in a save for each section and once a flight at most (FlightClient.enterZone). A tap skips it. Reduced Motion: the lens
-- stays behind him, and there are only the name and some of the sparks.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local Client = script.Parent.Parent
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))
local CineUI = require(Client:WaitForChild("UI"):WaitForChild("CineUI"))
local Glow = require(Client:WaitForChild("Pets"):WaitForChild("BlockFx")).Glow
local CorridorMath = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("CorridorMath"))
local ZonesConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("ZonesConfig"))

local HorizonFilm = {}

local FRONT, BACK, BEHIND, LENGTH = 0.44, 1.52, 2.14, 2.36 -- scene seconds: the lens is before him, starts back, is behind him again; the end
local SLOW = { At = 0.02, Speed = 0.3, For = 0.16, In = 0.04, Out = 0.14 } -- the slow beat in the gate: 0.2 real seconds more
local MOST = 3 -- real seconds the owner gave it
local SHORTEST = 1.7 -- seconds he is in a section at least, for its film to play
local OPEN = { 62, 34 } -- how far from the middle of a gate the lens may pass it: the opening is 144 x 84
local DIR, UP, RIGHT = CorridorMath.DIR, CorridorMath.UP, CorridorMath.RIGHT
local AWAY = CFrame.new(0, 5000, 0)
local WHITE = Color3.new(1, 1, 1)
local C, ANG = Color3.fromRGB, CFrame.Angles
local T = FXKit.T

local function smooth(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end
local function smoother(u)
	u = math.clamp(u, 0, 1)
	return u * u * u * (u * (u * 6 - 15) + 10)
end

-- the lens before him: Side = the side it goes round by, Angle = degrees off his nose and Drift = how far it steals on there, Far and High =
-- studs from him, Arc = studs it rises or dips on the way, Round = it goes on round him instead of back; From = where the name comes from
-- 2026-12-29: the lens stands behind his shoulder and looks ahead into the new section, and he turns to it (LOOKS); from before his face it saw only the
-- section he had just left
local WAYS = {
	{ Side = 1, Angle = 138, Drift = -12, Far = 17, High = -1, Arc = 2, Roll = -6, From = Vector2.new(1.2, 0) },
	{ Side = -1, Angle = 142, Drift = -8, Far = 18, High = 1, Arc = 9, Roll = 5, From = Vector2.new(-1.2, 0) },
	{ Side = 1, Angle = 132, Drift = 10, Far = 16, High = -5, Arc = -5, Roll = 4, From = Vector2.new(0, 0.8) },
	{ Side = -1, Angle = 146, Drift = -14, Far = 20, High = 1, Arc = 3, Roll = -4, From = Vector2.new(0.9, 0.7) },
}
local LOOKS = math.rad(108) -- how far he turns round to the lens while his name of the section stands there
-- his move, on top of his flight. Turn(u, side): his body against his line, u = 0..1 of it
local MOVES = {
	{ Pose = "horizonAwe", Turn = function(u, side) return ANG(0, 0, side * 2 * math.pi * smoother(u / 0.62)) end }, -- once round, and his arms fly open
	{ Pose = "star", Turn = function(u) return ANG(0.55 * math.sin(math.pi * u) ^ 0.7, 0, 0) end }, -- up on his wings, arms and legs flung wide
	{ Pose = "yes", Turn = function(u, side) return ANG(0.5 * math.sin(math.pi * u) ^ 0.7, 0, side * 0.8 * math.sin(2.5 * math.pi * u) * (1 - u)) end }, -- both fists pulled in: yes! He rocks from wing to wing
}

local function fx(tex, n, size, life, speed, color, more) -- sparks off a rim round him, which fly on with him
	if not tex then
		return nil
	end
	local spec = { tex = tex, locked = true, life = NumberRange.new(life * 0.6, life), size = FXKit.seq(size, 0.3), alpha = FXKit.fade(0, 0.08, 0.65), color = color, speed = NumberRange.new(speed * 0.4, speed), drag = 1.2,
		spread = Vector2.new(24, 24), spin = NumberRange.new(-160, 160), shape = Enum.ParticleEmitterShape.Cylinder, style = Enum.ParticleEmitterShapeStyle.Surface }
	for k, v in more or {} do
		spec[k] = v
	end
	return { n = n, spec = spec }
end
local LOOP, FLAT = { book = "loop" }, { light = 0, influence = 0.3 }
local PETAL = { book = "loop", light = 0, influence = 0.3 }

-- Of = its blocks { FilmCloud's name, how many times its size }, Hues = their colours, Lit = how many of the first Hues shine by themselves;
-- Cog = gears fly among them, so many studs across; Fx = its sparks; Sfx = its hit; Spin = the ring turns, in turns a second; Paint = the name's colour where the section's own does not fit
local LANDS = {
	[2] = { Of = { { "Bit", 2.6 } }, Hues = { C(255, 92, 108), C(255, 158, 66), C(255, 222, 84), C(110, 222, 110), C(84, 182, 255), C(196, 120, 255) }, Sfx = "HitMagic",
		Fx = function() return fx(T.petal, 14, { 0.9, 1.1, 0.4 }, 1.3, 26, FXKit.cs(C(255, 150, 210), C(150, 210, 255)), FLAT), fx(T.twinkle, 10, { 0.4, 1.6, 0.2 }, 1.1, 22, FXKit.cs(WHITE, C(255, 170, 230)), LOOP) end },
	[3] = { Of = { { "Lump1", 2.2 }, { "Lump2", 2 }, { "Bit", 2 } }, Hues = { C(120, 235, 255), C(66, 72, 104), C(88, 96, 134), C(52, 56, 84), C(74, 80, 116) }, Lit = 1, Sfx = "HitThunder1", Bolt = true,
		Fx = function() return fx(T.lightning, 10, { 3, 5, 2 }, 0.5, 24, FXKit.cs(WHITE, C(90, 220, 255)), LOOP) end },
	[4] = { Of = { { "Bit", 2.2 } }, Hues = { C(255, 236, 140), C(236, 240, 250), C(70, 170, 255), C(40, 84, 190) }, Lit = 1, Sfx = "ChoirHit",
		Fx = function() return fx(T.star5, 12, { 1, 1.5, 0.3 }, 1.3, 28, FXKit.cs(C(255, 228, 120)), { light = 0.2 }), fx(T.twinkle, 12, { 0.5, 1.8, 0.2 }, 1.2, 24, FXKit.cs(WHITE, C(150, 210, 255)), LOOP) end },
	[5] = { Of = { { "Clod1", 0.7 }, { "Clod2", 0.6 }, { "Bit", 2 } }, Hues = { C(206, 210, 224), C(168, 172, 190), C(136, 142, 166), C(110, 116, 144) }, Sfx = "HitCrater",
		Fx = function() return fx(T.dust, 10, { 1.4, 3, 3.6 }, 1.2, 20, FXKit.cs(C(226, 228, 240), C(150, 156, 180)), { light = 0, influence = 1, alpha = FXKit.fade(0.35, 0.1, 0.5) }) end },
	[6] = { Of = { { "Bit", 2.4 } }, Hues = { C(255, 206, 90), C(255, 96, 220), C(150, 84, 255), C(92, 54, 190) }, Lit = 1, Spin = 0.12, Sfx = "HitMagic",
		Fx = function() return fx(T.twinkle, 20, { 0.5, 2, 0.2 }, 1.3, 26, FXKit.cs(WHITE, C(255, 150, 240)), LOOP) end },
	[7] = { Of = { { "Bit", 1.7 }, { "Clod1", 0.55 }, { "Bit", 2.3 } }, Hues = { C(255, 196, 70), C(255, 120, 40), C(92, 46, 42), C(64, 34, 36) }, Lit = 2, Sfx = "HitCrater", Paint = C(255, 140, 50),
		Fx = function() return fx(T.ember, 30, { 1, 1.3, 0.2 }, 1.2, 36, FXKit.cs(C(255, 240, 160), C(255, 90, 30))), fx(T.cubeglow, 10, { 3, 5, 1 }, 0.9, 24, FXKit.cs(C(255, 220, 120), C(255, 90, 30)), { book = "pick", grid = 2 }) end },
	[8] = { Of = { { "Bit", 2.8 } }, Hues = { C(216, 246, 255), C(140, 222, 255), C(84, 180, 244), C(255, 216, 112) }, Sfx = "HitGlass",
		Fx = function() return fx(T.snow, 18, { 0.9, 1.4, 0.8 }, 1.4, 22, FXKit.cs(WHITE, C(170, 230, 255))) end },
	[9] = { Of = { { "Bit", 2.2 } }, Hues = { C(90, 255, 150), C(176, 104, 255), C(54, 54, 84), C(40, 40, 62) }, Lit = 2, Sfx = "HitBraam",
		Fx = function() return fx(T.cubestreak, 12, { 2, 4, 1 }, 0.7, 60, FXKit.cs(C(170, 255, 200), C(90, 255, 150)), { orient = Enum.ParticleOrientation.VelocityParallel, rot = NumberRange.new(-90), spin = NumberRange.new(0) }) end },
	[10] = { Of = { { "Bit", 2.4 } }, Hues = { C(255, 176, 60), C(160, 96, 255), C(40, 28, 66), C(28, 20, 48), C(58, 38, 92) }, Lit = 2, Spin = 0.55, Sfx = "HitSub", Paint = C(196, 146, 255),
		Fx = function() return fx(T.ember, 22, { 0.8, 1.4, 0.2 }, 1.2, 24, FXKit.cs(C(255, 214, 130), C(170, 90, 255))) end },
	[11] = { Of = { { "Bit", 2.6 } }, Hues = { C(255, 204, 72), C(250, 246, 236), C(236, 228, 212), C(255, 224, 130) }, Sfx = "BellToll", Paint = "gold",
		Fx = function() return fx(T.cubefeather or T.feather, 18, { 1.8, 2.6, 1.6 }, 1.5, 24, FXKit.cs(C(255, 236, 160), C(255, 200, 70)), FLAT) end },
	[12] = { Of = { { "Bit", 2.4 } }, Hues = { C(255, 226, 170), C(255, 164, 132), C(120, 226, 222), C(198, 240, 238) }, Lit = 1, Spin = 0.1, Sfx = "ChoirHit",
		Fx = function() return fx(T.star4, 16, { 0.6, 2.4, 0.2 }, 1.3, 24, FXKit.cs(WHITE, C(255, 214, 150))) end },
	[13] = { Of = { { "Bit", 2 }, { "Bit", 2.8 } }, Hues = { C(255, 222, 150), C(226, 176, 100), C(186, 118, 60), C(70, 222, 200) }, Spin = -0.2, Sfx = "BellToll", Cog = 5.5,
		Fx = function() return fx(T.grains or T.dust, 14, { 1, 1.8, 0.8 }, 1.2, 28, FXKit.cs(C(255, 236, 180), C(226, 164, 84)), FLAT) end },
	[14] = { Of = { { "Bit", 2.4 } }, Hues = { C(255, 216, 110), C(150, 226, 104), C(84, 186, 92), C(52, 134, 76), C(134, 92, 58) }, Lit = 1, Sfx = "HitMagic", Paint = C(255, 214, 60),
		Fx = function() return fx(T.petalFb or T.petal, 22, { 1.4, 1.8, 1 }, 1.5, 24, FXKit.cs(C(176, 240, 120), C(72, 176, 92)), PETAL) end },
	[15] = { Of = { { "Bit", 2.4 }, { "Lump1", 1.3 } }, Hues = { C(255, 126, 114), C(250, 238, 206), C(84, 222, 214), C(52, 170, 206) }, Sfx = "HitMagic",
		Fx = function() return fx(T.bubble, 22, { 1, 1.9, 2.1 }, 1.5, 22, FXKit.cs(WHITE, C(150, 245, 240))) end },
	[16] = { Of = { { "Bit", 2.6 } }, Hues = { C(255, 222, 120), C(255, 250, 238), C(255, 206, 190), C(206, 200, 255) }, Lit = 1, Sfx = "ChoirHit", Paint = "gold",
		Fx = function() return fx(T.star4, 20, { 0.6, 2.6, 0.2 }, 1.4, 26, FXKit.cs(WHITE, C(255, 226, 150))) end },
}

-- the ring of blocks: out of the gate before him, past the lens, and away behind him. It flies on with him; t = scene seconds
local function ring(land)
	local list, parts, cfs, dice = {}, {}, {}, Random.new()
	local n = if FXKit.low() then 24 else 44
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local cog = if land.Cog and assets and assets:FindFirstChild("FilmSets") then assets.FilmSets:FindFirstChild("TombCog", true) else nil -- a real one, out of the Chrono Wings' film: in the ring it never comes before his face
	cog = if cog and cog:IsA("Model") then cog:FindFirstChild("TombCog") else cog
	for i = 1, n do
		local of, hue = land.Of[i % #land.Of + 1], (i * 3) % #land.Hues + 1
		local p = nil
		if cog and i % 7 == 1 then
			p, of = cog:Clone(), { "TombCog", land.Cog / cog.Size.X }
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow, p.Transparency, p.CFrame = true, false, false, false, false, 0, AWAY
			p.Parent = FlightFilm.Room()
			hue = math.huge -- its own metal
		else
			p = FlightFilm.Cloud(of[1], 1, AWAY, land.Hues[hue])
		end
		if p then
			if hue <= (land.Lit or 0) then
				p.Material, p.Color = Enum.Material.Neon, Glow(land.Hues[hue])
			end
			table.insert(parts, p)
			table.insert(list, { P = p, Size = p.Size * of[2] * dice:NextNumber(1, 2), K = 1, Angle = 2 * math.pi * i / n + dice:NextNumber(-0.1, 0.1), Rim = dice:NextNumber(17, 22), Out = dice:NextNumber(8, 24),
				Ahead = dice:NextNumber(4, 16), Back = dice:NextNumber(52, 88), Axis = dice:NextUnitVector(), Tumble = dice:NextNumber(3, 8) })
		end
	end
	return function(t, base, eye)
		for i, b in list do
			local out, on = 1 - math.exp(-5 * t), 1 - math.exp(-9 * t)
			local a, r = b.Angle + 2 * math.pi * (land.Spin or 0) * t, b.Rim + b.Out * out
			local at = base * CFrame.new(math.cos(a) * r, math.sin(a) * r * 0.85, -(b.Ahead + 30 * on - b.Back * t))
			-- it grows as it leaves the gate, is gone before the lens comes back, and is never cut open by the lens
			local k = smooth(t / 0.05) * (1 - smooth((t - 1.2) / 0.4)) * smooth(((at.Position - eye).Magnitude - 3) / 7)
			cfs[i] = if k < 0.03 then AWAY else at * CFrame.fromAxisAngle(b.Axis, b.Tumble * t)
			if k >= 0.03 and math.abs(k - b.K) > 0.04 * b.K or t == 0 then
				b.K, b.P.Size = math.max(k, 0.03), b.Size * math.max(k, 0.03)
			end
		end
		workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
	end, parts
end

-- o: { Zone, First, Run }, First = he has never been here; returns the film, or nil when only the gate sounds
function HorizonFilm.Play(o)
	local z, r, State = o.Zone, o.Run, FlightFilm.State
	local zone, land = ZonesConfig.Get(z), LANDS[z]
	-- the tests film every section in one flight
	local again = r.Arrived and not (RunService:IsStudio() and workspace:GetAttribute("QAHorizons"))
	local through = zone and (zone.EndS - zone.StartS) / r.MaxSpeed < SHORTEST -- so fast that he would be out of it before he has read its name
	if not (o.First and not again and zone and land and not through and FlightFilm.Root()) then
		State.PlaySfx("WhooshFast")
		State.PlaySfx("SparkleRise", { Volume = 0.5 })
		return nil
	end
	local calm = State.Settings.ReducedMotion == true
	local way, move = WAYS[(z - 2) % #WAYS + 1], MOVES[(z - 2) % #MOVES + 1]
	local accent = zone.Colors.Accent
	local film = nil
	local function me()
		return FlightFilm.Root().Position
	end

	-- the lens from him: from the game's own place behind him round to his face and back
	local function round(t)
		local a, b = smoother((t - 0.05) / (FRONT - 0.05)), smoother((t - BACK) / (BEHIND - BACK))
		if calm then
			a, b = 0, 0
		end
		local face = math.rad(way.Angle + way.Drift * math.clamp((t - FRONT) / (BACK - FRONT), 0, 1))
		local turn = math.pi + (face - math.pi) * a + ((if way.Round then -math.pi else math.pi) - face) * b
		local near, out = a * (1 - b), math.sin(math.pi * a) + math.sin(math.pi * b)
		local flat = 16 + (way.Far - 16) * near + 3 * out
		return (DIR * math.cos(turn) + RIGHT * way.Side * math.sin(turn)) * flat + UP * (5 + (way.High - 5) * near + way.Arc * out)
	end
	local view = workspace.CurrentCamera
	local mm0 = 12 / math.tan(math.rad(view.FieldOfView / 2))
	local off = view.CFrame.Position - me() - round(0) -- where the flight had the lens: the film takes it from there
	local tilt = view.CFrame.Position + view.CFrame.LookVector * 46 - me() - DIR * 30
	local function left(t)
		return 1 - smooth(t / (if calm then 1.6 else 0.3))
	end
	local function eye()
		local t = film.T
		local s, ox, oy = CorridorMath.toCorridor(me() + round(t) + off * left(t))
		local k = smooth(t / 0.05) * (1 - smooth((math.abs(s - zone.StartS) - 24) / 24)) -- how much the walls round the gate are beside it
		local x, y = math.clamp(ox, -98, 98), math.max(oy, -40)
		return CorridorMath.worldPos(s, x + (math.clamp(x, -OPEN[1], OPEN[1]) - x) * k, y + (math.clamp(y, -OPEN[2], OPEN[2]) - y) * k)
	end
	local function look()
		local t = film.T
		local w = if calm then 0 else smoother((t - 0.08) / (FRONT - 0.08)) * (1 - smoother((t - BACK - 0.12) / (BEHIND - BACK - 0.12)))
		return me() + (DIR * 30 + tilt * left(t)):Lerp(UP * -0.13 * way.Far, w) -- he stands over the name
	end

	local title = CineUI.ZoneTitle({ Name = zone.ShortName, Paint = land.Paint or accent, From = way.From, In = if calm then 0.05 else 0.3, Out = if calm then LENGTH - 0.35 else BACK + 0.2, Calm = calm })
	local sparks = FlightFilm.Fx("Horizon", FXKit.layers(land.Fx()))
	sparks.part.Size = Vector3.new(20, 1, 20)
	local fly, blocks = nil, {}
	if not calm then
		fly, blocks = ring(land)
	end
	local function clear()
		title.Destroy()
		sparks.part:Destroy()
		for _, p in blocks do
			p:Destroy()
		end
	end
	local function base()
		local p = me()
		return CFrame.lookAt(p, p + DIR, UP)
	end
	local ACROSS = ANG(-math.pi / 2, 0, 0) -- its Top along his line

	local cues = {}
	local function sfx(t, key, opts)
		table.insert(cues, { At = t, Sfx = key, Opts = opts })
	end
	local function act(t, fn)
		table.insert(cues, { At = t, Do = fn })
	end
	local function spray(share)
		return function()
			FlightFilm.Emit("Horizon", base() * ACROSS, nil, share)
		end
	end
	sfx(0.01, land.Sfx, { Volume = 0.5 }) -- (it rings through the whole three seconds)
	act(0.03, spray(1))
	sfx(FRONT, "SparkleRise", { Volume = 0.5 })
	if not calm then
		act(0.01, function()
			FXKit.pulse(me() + DIR * 20, accent, 50, 0.3)
			for side = -1, if land.Bolt then 1 else -2, 2 do
				FlightFilm.Bolt(me() + DIR * 60 + RIGHT * 34 * side, accent, 3, side < 0, 8)
			end
		end)
		sfx(0.08, "WhooshFast")
		act(0.12, function()
			State.FilmAlone = "Clear" -- CorridorVFXClient: no rings between the lens and his face
		end)
		act(FRONT - 0.04, spray(0.7))
		act(FRONT + 0.1, function()
			State.CineWings = "flare"
			if land.Bolt then
				FlightFilm.Bolt(me() - DIR * 40 + RIGHT * 22 * way.Side, accent, 3, false, 8)
			end
		end)
		act(BACK - 0.05, function()
			State.CineWings = "launch"
		end)
		sfx(BACK - 0.02, "WingFlapBig")
		sfx(BACK + 0.12, "WhooshBy")
		act(BACK + 0.2, function()
			State.CineWings, State.FilmAlone = nil, nil
			FlightFilm.Lines(0.8, WHITE)
		end)
	end

	local mm = 24
	film = FlightFilm.Play({
		Name = "Horizon " .. z,
		Brief = true,
		Skip = BEHIND,
		SkipAfter = 0.4,
		Film = { Length = LENGTH, Slow = { SLOW }, Cues = cues, Shots = if calm then { { At = 0, Cam = eye, Look = look, Mm = mm0 } } else {
			{ At = 0, Cam = eye, Look = look, Mm = { mm0, mm }, Roll = { 0, way.Roll }, Ease = "In" },
			{ At = FRONT, Cam = eye, Look = look, Mm = { mm, mm + 3 }, Roll = { way.Roll, way.Roll * 0.4 }, Ease = "Linear" },
			{ At = BACK, Cam = eye, Look = look, Mm = { mm + 3, mm0 }, Roll = { way.Roll * 0.4, 0 }, Ease = "Out" },
		} },
		-- his own speed. Where his stamina would not last to the end he flies slower, so that the fall never cuts it off
		Pace = function(f)
			return r.MaxSpeed * math.clamp(r.Stamina / (f.Length - f.T + 0.3), 0.1, 1)
		end,
		Turn = if calm then nil else function(t)
			local u = (t - FRONT - 0.06) / (BACK - FRONT - 0.02)
			return if u <= 0 or u >= 1 then CFrame.identity else ANG(0, -way.Side * LOOKS * smooth(u / 0.22) * (1 - smooth((u - 0.8) / 0.2)), 0) * move.Turn(u, way.Side)
		end,
		Step = function(f)
			local t = f.T
			local at = base()
			sparks.part.CFrame = at * ACROSS
			title.At(t)
			if fly then
				fly(t, at, workspace.CurrentCamera.CFrame.Position)
				FlightFilm.Lean(move.Pose, smooth((t - FRONT - 0.1) / 0.3) * (1 - smooth((t - BACK + 0.12) / 0.3)))
			end
		end,
		Done = function(why)
			State.CineWings, State.FilmAlone = nil, nil
			clear()
			if RunService:IsStudio() and why == "End" and film.Real > MOST then
				warn(string.format("[HorizonFilm] section %d takes %.2f real seconds, %.1f are allowed", z, film.Real, MOST))
			end
		end,
	})
	if film then
		r.Arrived = true
	else
		clear()
	end
	return film
end

return HorizonFilm
