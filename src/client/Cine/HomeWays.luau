--!nocheck
-- Cine/HomeWays (2026-12-23, docs/FILM_VARIETY.md section 8; owner: "Some of our animations / cutscenes are repetitive"): three more ways
-- to tell the homecoming, each known by its first picture. HomecomingFilm plays them by turns with its own and keeps for all four: the
-- evening and the noon after it, the money, the length, the skip, who the pets are and where they stand in the end. It begins them at its
-- scene second FROM, 0.6: what is told here before that only leads there, and no sound or cue belongs into it. After L he has the stick:
-- of what is made here only Pets still runs then, until all of them are down.
--   2 too fast     he comes in flat over the lawn beside the lens, digs his heels in, turf flying, and stops with his nose at the glass
--   3 express      a small fat cloud trots in with him on its back, shakes itself like a wet dog, and as he thuds on his seat it bursts into
--                  puffs that fade: there he sits among the pets he saved
--   4 there he is  between blades of grass: a winged shadow on the lawn, the pets run together round it and look up; he comes down flat, arms
--                  wide, they catch him in the air and go down with him in one movement: his face at the bottom of the heap (2026-12-27,
--                  owner: "you landed then did the fall"; he never stands before they let him up)
-- HomeWays[n](c) -> { Shots, Cues, Him = fn(t) -> CFrame, Body = fn(rig, t, x), Pets = fn(pets, t, left), Step = fn(film, t, x), Done = fn(pets) }
--   t = scene second, x = since K, when he stops, sits or lands; Him = his HumanoidRootPart; left = pets still to be built
--   c: K, L (the end), home (where he stands in the end, facing the pad), stand (its height over the grass), sx, h(x, y, z) (a place seen from
--      there: + x his pen's side, + z away from the pad), Behind Ahead (the player's own camera), pvc, land(p) (a pet), smooth out
local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local CloudWall = require(script.Parent:WaitForChild("CloudWall"))
local FXKit = require(Flight:WaitForChild("FXKit"))
local BlockFx = require(script.Parent.Parent:WaitForChild("Pets"):WaitForChild("BlockFx"))
local UITheme = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))

local HomeWays = {}

local RGB = Color3.fromRGB
local D = math.rad(1)
local FLUFF = RGB(255, 247, 242)
local WARM = { Tint = RGB(255, 240, 222), Contrast = 0.07, Saturation = 0.08, In = 0.12 }
local POSES = BodyPose.POSES

local function V(x, y, z)
	return Vector3.new(x, y or 0, z or 0)
end
local function deg(p) -- a pose written in degrees
	for k, v in p do
		if k ~= "RootDrop" then
			p[k] = v * D
		end
	end
	return p
end
local function sfx(list, at, key, opts)
	table.insert(list, { At = at, Sfx = key, Opts = opts })
end
local function act(list, at, fn)
	table.insert(list, { At = at, Do = fn })
end
local made = {} -- what stands in the hub for this film only
local function mine(p)
	table.insert(made, p)
	return p
end
-- a puff of the cloud that brings him, `wide` studs across. high = 0 its underside, 1 its back in the sun
local SHADE, SUN = RGB(196, 204, 246), RGB(255, 246, 234)
local function puff(c, pic, wide, high, clear)
	local p = CloudWall.Puff(pic, wide, SHADE:Lerp(SUN, high), FlightFilm.Room())
	p.P.CFrame, p.Im.ImageTransparency, p.Clear, p.Big = CFrame.new(c.h(0, -40, 0)), clear, clear, wide
	mine(p.P)
	return p
end
local function clear(c, pets)
	for _, p in made do
		p:Destroy()
	end
	table.clear(made)
	for _, p in pets do
		if p.model.Parent then
			c.pvc.SetRevealLook(p.model, nil)
		end
	end
end
local function block(size, color)
	local p = mine(Instance.new("Part"))
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	p.Material, p.TopSurface, p.BottomSurface = Enum.Material.SmoothPlastic, Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Size, p.Color = size, color
	p.Parent = FlightFilm.Room()
	return p
end
-- a piece of torn-up lawn (tools/art/landing_set.py), `size` times its own size; a plain block until the models are in
local function turf(name, size, color)
	local q = BlockFx.Piece(name)
	local p = if q then mine(q[""].p) else block(V(1, 0.8, 1), color)
	p.Size *= size
	p.Parent = FlightFilm.Room()
	return p
end
local function shine(at) -- a soft light from the lens' side: the low sun stands behind them all
	local lamp = Instance.new("PointLight")
	lamp.Color, lamp.Range, lamp.Brightness, lamp.Shadows = RGB(255, 238, 212), 26, 1.5, false
	local holder = block(V(0.2, 0.2, 0.2), RGB(255, 255, 255))
	holder.Transparency, holder.CFrame, lamp.Parent = 1, CFrame.new(at), holder
	return holder
end
-- one pose after another: { pose, from when, over how long } ...
local function chain(c, rig, t, keys, mix)
	local first = BodyPose.Get(keys[1][1], rig)
	BodyPose.Mix(first, first, 0, mix)
	for i = 2, #keys do
		local k = c.smooth((t - keys[i][2]) / keys[i][3])
		if k > 0 then
			BodyPose.Mix(mix, BodyPose.Get(keys[i][1], rig), k, mix)
		end
	end
	return mix
end
-- the shadow of a pair of wings: their picture in the HUD, black, on a sheet nobody sees
local function wingShadow(at)
	local sheet, dark = block(V(1, 0.05, 1), Color3.new(0, 0, 0)), Instance.new("Decal")
	dark.Texture, dark.Color3, dark.Face, dark.Parent = UITheme.image("icon_wings") or "", Color3.new(0, 0, 0), Enum.NormalId.Top, sheet
	sheet.Transparency, sheet.CFrame = 1, CFrame.new(at)
	return sheet, dark
end
-- a pet runs from one place to another and is there after so many seconds, its front to `face`
local function walk(c, p, from, to, seconds, face)
	local m = p.model
	c.pvc.SetRevealAir(m, false)
	if from then
		c.pvc.MoveRevealPet(m, CFrame.lookAt(from, V(to.X, from.Y, to.Z)))
	end
	local dur = c.pvc.RevealWalkTo(m, to, 1, face)
	c.pvc.RevealWalkTo(m, to, math.clamp(dur / math.max(seconds, 0.05), 0.8, 5), face)
end
-- the last picture's way: from where the lens is up behind him, where the player's own camera stands
local function rise(c, at, points)
	local way = FlightFilm.Path(points)
	return function(t)
		return way(c.smooth((t - at) / (c.L - 0.12 - at)))
	end
end

------------------------------------------------------------------------------------------------ 2: too fast

-- his heels dug in, all of him thrown back (the arms go round by themselves); up on his toes, his nose at the glass
POSES.skidBack = deg({ Root = V(27), RootDrop = V(0.2), Waist = V(-10), Neck = V(-16), LLeg = V(26, 0, -14), RLeg = V(8, 0, 12), LKnee = V(-6), RKnee = V(-22) })
POSES.skidNose = deg({ Root = V(-17), RootDrop = V(0.02), Waist = V(-16), Neck = V(24), LArm = V(-62, 0, -46), RArm = V(-62, 0, 46), LElbow = V(12), RElbow = V(12), LLeg = V(16, 0, -5), RLeg = V(16, 0, 5), LKnee = V(-6), RKnee = V(-6) })
local EARTH, GRASS = RGB(126, 86, 58), RGB(104, 196, 84)

HomeWays[2] = function(c)
	local K, L, h, stand, smooth, State = c.K, c.L, c.h, c.stand, c.smooth, FlightFilm.State
	local X = h(1, 0, 0) - h(0, 0, 0) -- his way, toward his pen
	local DIG, SKID = 0.66, 26 -- his heels go down; studs until he stands
	local FAST = 2 * SKID / (K - DIG)
	local film, sprayAt, foot = nil, 0, 1
	local mix = {}

	local function along(t)
		if t < DIG then
			return -SKID - FAST * (DIG - t)
		end
		return -SKID * math.max(0, (K - t) / (K - DIG)) ^ 2
	end
	local function him(t)
		local y = 2.7 + 8 * (1 - smooth(t / 0.42)) -- down out of the sky, flat over the grass, up on his heels
		y += (stand - y) * smooth((t - DIG + 0.2) / 0.2)
		local p = h(along(t), y, 0)
		local to = CFrame.lookAt(p, p + X)
		if t < K then
			return to * CFrame.Angles(-64 * D * (1 - smooth((t - DIG + 0.18) / 0.2)), 0, 0)
		end
		return to:Lerp(c.home, smooth((t - K - 0.3) / (L - K - 0.4)))
	end

	-- two short furrows as wide as his shoes, piece behind piece, and the turf out of them
	local furrows, clods = {}, {}
	local PIECE, LONG = 3, 4 -- studs of one piece; how many lie behind each heel
	for i = 1, 2 * LONG do
		local p = turf("LandTrack", V(1, 1, 0.8), EARTH)
		p.Transparency = 1
		furrows[i] = { Part = p, Size = p.Size, Row = if i > LONG then 1 else -1, Back = (i - 1) % LONG }
	end
	for i = 1, if FXKit.DeviceScale < 1 then 12 else 24 do
		local side = if i % 2 == 0 then 1 else -1
		local s = (0.34 + 0.42 * math.random()) * (1.5 - 0.95 * i / 24) * (if i % 4 == 0 then 0.5 else 1) -- the first ones fly far from the lens, the last ones, right before it, are crumbs
		local at = DIG + 0.04 + (K - DIG - 0.34) * (i - 1) / 24 * (if FXKit.DeviceScale < 1 then 2 else 1)
		clods[i] = { Part = turf("LandClod" .. i % 3 + 1, s, if i % 3 == 0 then EARTH else GRASS), At = at, Size = s,
			From = h(along(at) + 1.6, 0.1, side * 0.6), To = X * (6 + 22 * math.random() * (K - at)) + (h(0, 0, 1) - h(0, 0, 0)) * side * (7 + 7 * math.random()) + V(0, 13 + 12 * math.random()),
			Spin = V(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * 24 }
		clods[i].Part.CFrame = CFrame.new(h(0, -20, 0))
	end
	local T = FXKit.T
	local function thrown(tex, n, size, color, more)
		if not tex then
			return nil
		end
		local spec = { tex = tex, life = NumberRange.new(0.34, 0.56), size = FXKit.seq(size, 0.3), alpha = FXKit.fade(0, 0.05, 0.75), color = color, speed = NumberRange.new(14, 34), spread = Vector2.new(30, 34), accel = V(0, -62),
			light = 0, influence = 1, dir = Enum.NormalId.Front, spin = NumberRange.new(-300, 300), shape = Enum.ParticleEmitterShape.Box }
		for k, v in more or {} do
			spec[k] = v
		end
		return { n = n, spec = spec }
	end
	FlightFilm.Fx("Turf", FXKit.layers(
		thrown(T.cubes, 4, { 0.3, 0.26, 0.16 }, FXKit.cs(RGB(96, 186, 72), RGB(128, 208, 96)), { book = "pick", grid = 2 }),
		thrown(T.cubes, 7, { 0.34, 0.28, 0.16 }, FXKit.cs(EARTH, RGB(160, 116, 80)), { book = "pick", grid = 2 }),
		thrown(T.smoke or T.dust, 1, { 1.2, 2.6, 3.6 }, FXKit.cs(RGB(244, 232, 208)), { book = if T.smoke then "once" else nil, alpha = FXKit.fade(0.7, 0.1, 0.35), speed = NumberRange.new(2, 6), accel = V(0, 2) })))
		.part.Size = V(2.4, 0.4, 0.6)

	-- beside his way, and he gains on it; then low before him, up to his face as he comes; back and round behind him
	local function beside()
		local t = film.T
		return h(-46 + 29 * smooth(t / DIG), 1, 12.5 - 2 * smooth(t / DIG))
	end
	local function besideLook()
		return him(film.T).Position + X * 1.6 + V(0, 0.4)
	end
	local nose = h(3.4, stand + 1.2, 0.3)
	local function front()
		local u = smooth((film.T - DIG) / (K - DIG))
		return h(6.4 - 3 * u, 0.9 + (stand + 0.3) * smooth((film.T - 0.94) / (K - 0.98)), 2.6 - 2.3 * u)
	end
	local function frontLook()
		return him(film.T).Position + V(0, -0.7 + 1.85 * smooth((film.T - 0.9) / (K - 0.94)))
	end
	local BACK = K + 0.25
	local round = rise(c, BACK, { nose, h(9, stand + 2.2, 6.4), c.Behind })

	local cues = {}
	sfx(cues, 0.61, "WhooshBy", { Volume = 0.8 })
	sfx(cues, DIG, "BodyThud", { Volume = 0.6 })
	sfx(cues, DIG, "HeelSkid", { Pitch = 0.7 })
	sfx(cues, DIG, "HitSub", { Volume = 0.25 })
	sfx(cues, DIG + 0.02, "RockDebris", { Volume = 0.7 })
	sfx(cues, DIG + 0.04, "WhooshLow")
	sfx(cues, DIG + 0.34, "RockDebris", { Volume = 0.5, Pitch = 1.2 })
	table.insert(cues, { At = DIG, Shake = { 0.9, K - DIG } })
	sfx(cues, K - 0.06, "Hush", { For = 0.42, To = 0.05 }) -- eye to eye
	sfx(cues, K - 0.02, "TimingTick", { Volume = 0.6, Pitch = 1.3 })
	sfx(cues, K + 0.2, "SighOut")

	return {
		Cues = cues,
		Shots = {
			{ At = 0, Cam = beside, Look = besideLook, Mm = { 22, 26 }, Roll = { -5, 2 }, Hand = 0.3, Ease = "Linear", Grade = WARM },
			{ At = DIG, Cam = front, Look = frontLook, Mm = { 24, 20 }, Hand = 0.2, Ease = "Linear" },
			{ At = BACK, Cam = function() return round(film.T) end, Look = function()
				return (c.home.Position + V(0, 1.1)):Lerp(c.Ahead, smooth((film.T - BACK) / (L - 0.12 - BACK)))
			end, Mm = { 20, 17.1 }, Ease = "InOut", Grade = { In = 0.8 } },
		},
		Him = him,
		Body = function(rig, t, x)
			if x < 0 then
				local k = smooth((t - DIG + 0.18) / 0.2)
				BodyPose.Mix(BodyPose.Get("flight", rig), POSES.skidBack, k, mix)
				local a = -960 * math.max(0, t - DIG)
				for i, arm in { "LArm", "RArm" } do -- they go round like a windmill's
					local turn = (a + 180 * i) % 360 - 180
					mix[arm] = (BodyPose.Get("flight", rig)[arm] or V(0)):Lerp(V(turn, 0, if i == 1 then -26 else 26) * D, k)
				end
				BodyPose.Mix(mix, POSES.skidNose, smooth((x + 0.1) / 0.1), mix)
			else -- there he stands; a deep breath, all the air out again
				chain(c, rig, x, { { "skidNose" }, { "chestOut", 0.12, 0.15 }, { "sagged", 0.36, 0.18 }, { "stand", 0.62, 0.3 } }, mix)
			end
			BodyPose.Apply(rig, mix, 1)
			if t > DIG then
				BodyPose.Ground(rig)
			end
		end,
		Pets = function(pets, t)
			for _, p in pets do -- they get there after him, when the lens is out of their way
				if not p.down and p.model.Parent then
					local u = smooth((t - K - 0.5 - 0.15 * p.i) / 0.4)
					if u >= 1 then
						c.land(p)
					else
						local from = h(p.hand * (15 + p.r), 8, -9 - 6 * p.i)
						local goal = from:Lerp(p.spot, u)
						c.pvc.MoveRevealPet(p.model, CFrame.lookAt(goal, goal + (p.spot - from) * V(1, 0, 1)), true)
						c.pvc.SetRevealGait(p.model, t * 60, true)
					end
				end
			end
		end,
		Step = function(f, t, x)
			film = f
			State.CineWings = if f.Skipped or x > 0.5 then nil elseif t < DIG - 0.16 then "hover" else "flare"
			if x < 0.5 then
				FlightFilm.Lamp()
			end
			if t >= DIG and x < -0.24 and t > sprayAt then
				sprayAt = t + 0.03
				foot = -foot -- out of one furrow, then the other, to its own side: never up at his face or the lens
				local heel = h(along(t) + 1.7, 0.3, 0.6 * foot)
				FlightFilm.Emit("Turf", CFrame.lookAt(heel, h(along(t) + 2.7, 1.2, 1.6 * foot)), nil, 1 - 0.5 * smooth((x + 0.4) / 0.4))
			end
			local gone = smooth((x - 0.35) / 0.55) -- the grass closes over it again
			local from, to = -SKID + 1.4, along(t) + 1.5
			for _, q in furrows do
				local cell = math.floor(to / PIECE) - q.Back
				local age = to / PIECE - cell -- below 1: his heel is still in it
				local k = (1 - smooth((age - 1.4) / (LONG - 1.4))) * (1 - gone)
				local on = t >= DIG and cell * PIECE >= from - PIECE and k > 0.28 and not f.Skipped -- (narrower it is a string on the grass)
				q.Part.Transparency = if on then 0 else 1
				if on then
					local long = math.clamp(age, 0.04, 1) * math.min(1.5 * k, 1)
					q.Part.Size = q.Size * V(long, 0.4 + 0.6 * k, k)
					q.Part.CFrame = CFrame.lookAlong(h((cell + long / 2) * PIECE, 0.13 * k, 0.72 * q.Row), c.home.LookVector * (if cell % 2 == 0 then 1 else -1))
				end
			end
			for _, q in clods do
				local s = t - q.At
				if s > 0 then
					local p = q.From + q.To * s - V(0, 31 * s * s)
					local ground = q.From.Y + 0.1 - q.Size * gone
					local down = p.Y < ground and s > 0.1
					if down and not q.Down then
						q.Down = s
					end
					local k = q.Down or s
					q.Part.CFrame = (CFrame.new(q.From + (q.To * k) * V(1, 0, 1)) + V(0, if q.Down then ground - q.From.Y else p.Y - q.From.Y)) * CFrame.Angles(q.Spin.X * k, q.Spin.Y * k, q.Spin.Z * k)
				end
			end
		end,
		Done = function(pets) clear(c, pets) end,
	}
end

------------------------------------------------------------------------------------------------ 3: express

POSES.rideCloud = deg({ Root = V(3), RootDrop = V(1), Waist = V(-5), Neck = V(6), LArm = V(-6, 0, -14), RArm = V(-6, 0, 14), LElbow = V(8), RElbow = V(8), LLeg = V(66, 0, -36), RLeg = V(66, 0, 36), LKnee = V(-52), RKnee = V(-52) })
POSES.rideShaken = deg({ Root = V(12), RootDrop = V(0.96), Waist = V(8), Neck = V(-8), LArm = V(132, 0, -48), RArm = V(132, 0, 48), LElbow = V(24), RElbow = V(24), LLeg = V(78, 0, -42), RLeg = V(78, 0, 42), LKnee = V(-22), RKnee = V(-22) })
POSES.tossed = deg({ Root = V(24), RootDrop = V(0.5), Waist = V(-14), Neck = V(4), LArm = V(120, 0, -78), RArm = V(120, 0, 78), LElbow = V(20), RElbow = V(20), LLeg = V(74, 0, -26), RLeg = V(58, 0, 26), LKnee = V(-34), RKnee = V(-52) })
POSES.getUp = deg({ RootDrop = V(0.45), Waist = V(-32), Neck = V(26), LArm = V(34, 0, -14), RArm = V(34, 0, 14), LElbow = V(20), RElbow = V(20), LLeg = V(74, 0, -10), RLeg = V(52, 0, 8), LKnee = V(-92), RKnee = V(-78) })

HomeWays[3] = function(c)
	local K, L, h, stand, smooth, State = c.K, c.L, c.h, c.stand, c.smooth, FlightFilm.State
	local STOP, SHAKE, TOSS = 0.86, 0.88, 1.14 -- the cloud stands, between his seat and the lens; shakes itself; he goes off its back
	local come, comeLong = FlightFilm.Path({ h(30, 0, 1), h(12, 0, 0.6), h(5.6, 0, 2.8), h(2.6, 0, 5.8) })
	local film, seen, puffAt = nil, false, 0
	local mix, mid = {}, c.home.Position -- mid = the cloud's middle
	local lamp = shine(V(0, 0, 0))

	-- the cloud (2027-01-01, owner: clouds "feel too solid / opaque"; it was one pile of bricks): soft heaps, the pictures of the screen's clouds, large ones in
	-- the middle and thinner ones of all sizes over its rim, before him and behind him. { across, up, along, picture, width, how see-through }
	local TALL = 4.1
	local HIGH = 0.5 + TALL / 2 -- its middle over the grass: its feet show under its hem
	local puffs, feet = {}, {}
	for i, o in {
		{ 0, 0, 0, 1, 8.2, 0 }, { 0.4, -0.5, -1.9, -3, 7, 0 }, { -0.4, -0.5, 1.9, 3, 7.2, 0 }, { -1.9, -0.3, 0.3, -1, 6, 0.05 }, { 1.9, -0.3, -0.3, 1, 6.2, 0.05 },
		{ -2.4, 0.2, -2.4, 1, 3.8, 0.12 }, { 2.4, 0.3, 2.3, -1, 4, 0.12 }, { 2.3, 0.4, -2.6, 3, 3.6, 0.2 }, { -2.4, 0.5, 2.5, -3, 3.8, 0.2 }, { 0.2, -0.2, -4, -1, 3.2, 0.2 }, { -0.2, -0.1, 4, 1, 3.4, 0.2 },
		{ -3, -0.9, 0.4, 4, 4.4, 0.3 }, { 3, -0.9, -0.4, -5, 4.6, 0.3 }, { 0.5, -1.3, -3.2, 5, 4, 0.35 }, { -0.5, -1.3, 3.2, -4, 4.2, 0.35 },
		{ -1.7, 1.5, -1.6, 3, 2, 0.35 }, { 1.8, 1.4, 1.7, 1, 2.1, 0.35 }, { 3.6, 0.5, 0.6, -3, 1.8, 0.45 }, { -3.6, 0.6, -0.7, 1, 1.7, 0.45 }, { 1.2, 0.9, -4.4, -1, 1.5, 0.45 }, { -1.2, 1, 4.5, 3, 1.6, 0.45 },
	} do
		local p = puff(c, o[4], o[5], math.clamp(0.7 + o[2] / 2.6, 0, 1), o[6])
		p.At, p.Im.Rotation = V(o[1], o[2], o[3]), 10 * math.sin(2 * i)
		p.Roll = p.Im.Rotation
		table.insert(puffs, p)
	end
	for i = 1, 4 do
		feet[i] = puff(c, if i % 2 == 0 then 3 else -1, 2.6, 0.3, 0.05)
		feet[i].Roll = 0
		table.insert(puffs, feet[i])
	end

	local function trot(t) -- where the cloud is, its stride's turn, how much it is on its way
		local u = math.clamp(t / STOP, 0, 1)
		local s, fast = 1 - (1 - u) ^ 1.7, math.min(1, 2.4 * (1 - u))
		local p, d = come(s), come(math.min(s + 0.02, 1)) - come(math.max(s - 0.02, 0))
		return CFrame.lookAt(p, p + d * V(1, 0, 1)), 2 * math.pi * s * comeLong / 5, fast
	end
	local function back(t) -- its body: up and down with the stride, down in front as it stops, shaken from side to side
		local base, ph, fast = trot(t)
		local shake = math.sin((t - SHAKE) * 2 * math.pi * 7) * smooth((t - SHAKE) / 0.05) * (1 - smooth((t - TOSS) / 0.16))
		local brake = math.sin(math.pi * math.clamp((t - STOP + 0.16) / 0.26, 0, 1))
		return base * CFrame.new(0, HIGH + 0.45 * math.abs(math.sin(ph)) * fast - 0.3 * brake, 0) * CFrame.Angles((5 * math.sin(ph) * fast - 9 * brake) * D, 7 * shake * D, 18 * shake * D), shake, brake
	end
	local arrive = c.home * CFrame.Angles(0, math.pi, 0) -- his face to the lens
	local function seat(t)
		return back(t) * CFrame.new(0, TALL / 2 - 0.45 + stand, 0.3)
	end
	local function him(t)
		local x = t - K
		if t < TOSS then
			return seat(t)
		elseif x < 0 then
			local u = (t - TOSS) / (K - TOSS)
			return seat(TOSS):Lerp(arrive, u) + V(0, 15 * u * (1 - u))
		end
		return c.home * CFrame.Angles(0, -math.pi * c.sx * (1 - smooth((x - 0.35) / (L - K - 0.45))), 0) + V(0, 0.8 * math.abs(math.sin(math.pi * x / 0.17)) * math.exp(-12 * x))
	end

	FlightFilm.Fx("Fluff", FXKit.layers(
		FlightFilm.Drum(FXKit.T.smoke or FXKit.T.dust, 3, NumberRange.new(9, 20), { 0.6, 1.1, 1.3 }, NumberRange.new(0.25, 0.45), FXKit.cs(Color3.new(1, 1, 1), FLUFF), { book = if FXKit.T.smoke then "once" else nil, alpha = FXKit.fade(0.15, 0.05, 0.5), light = 0.1, influence = 0.8, spread = Vector2.new(60, 60), accel = V(0, -46) }), -- like drops off a wet dog: down, clear of his face
		FlightFilm.Drum(FXKit.T.feather, 1, NumberRange.new(8, 18), { 0.6, 0.7, 0.5 }, NumberRange.new(0.7, 1.1), FXKit.cs(Color3.new(1, 1, 1)), { alpha = FXKit.fade(0, 0.05, 0.7), light = 0.1, influence = 0.8, spin = NumberRange.new(-200, 200) })))
		.part.Size = V(5, 3, 5)

	local function beside() -- beside it as it trots, a little slower than it is
		local u = smooth(film.T / STOP)
		return h((18 - 14.5 * u) * 1.12, 1.7, (12.6 + 3.4 * u) * 1.28) -- (from further off with a longer lens: the bare beam of the ruins stays over the picture)
	end
	local function besideLook()
		return trot(film.T).Position + V(0, 3.9)
	end
	local CLOSE = 0.85
	local low, near = h(-1.6, 1.2, 18.5), h(-2.7, 1.1, 9.4)
	local function spot() -- still while it shakes, in on him as it runs off past the lens
		return low:Lerp(near, smooth((film.T - K - 0.04) / 0.28)) + (h(0.7, 0, 0) - h(0, 0, 0)) * math.max(0, K - film.T)
	end
	local function spotLook()
		local x = film.T - K
		return h(2.2, 2.5, 5.8):Lerp(h(1, 4.8, 2), smooth((x + 0.4) / 0.2)):Lerp(h(0.3, 2.9, 0), smooth((x + 0.1) / 0.3)) -- up with him, down with him
	end
	local UPP = K + 0.34
	local round = rise(c, UPP, { near, h(-3.6, 3.6, 11.6), c.Behind })

	local cues = {}
	sfx(cues, 0.61, "CloudTrot", { From = 0.61 }) -- its pats begin with the cloud, at scene second 0
	sfx(cues, SHAKE, "WetDogShake")
	sfx(cues, SHAKE + 0.02, "Whirl", { Volume = 0.5 })
	sfx(cues, TOSS, "WhooshFast", { Volume = 0.8 })
	sfx(cues, TOSS + 0.06, "Hush", { For = K - TOSS - 0.08, To = 0.1 })
	sfx(cues, K, "BodyThud")
	sfx(cues, K, "HitSub", { Volume = 0.3 })
	sfx(cues, K, "RevealPop", { Volume = 0.7 })
	table.insert(cues, { At = K, Shake = { 0.8, 0.25 } })
	act(cues, K, function() FlightFilm.Emit("HomeDust", c.home * CFrame.new(0, 0.6 - stand, 0), nil, 0.3) end)
	sfx(cues, K, "CloudHit", { Volume = 0.45 }) -- and the cloud bursts

	local close = { At = CLOSE, Cam = spot, Look = spotLook, Mm = 32, Hand = 0.2, Ease = "Linear" }
	return {
		Cues = cues,
		Shots = {
			{ At = 0, Cam = beside, Look = besideLook, Mm = { 36, 34 }, Hand = 0.2, Ease = "Linear", Grade = WARM },
			close,
			{ At = UPP, Cam = function() return round(film.T) end, Look = function()
				return h(0.3, 2.9, 0):Lerp(c.Ahead, smooth((film.T - UPP) / (L - 0.12 - UPP)))
			end, Mm = { 26, 17.1 }, Ease = "InOut", Grade = { In = 0.8 } },
		},
		Him = him,
		Body = function(rig, t, x)
			chain(c, rig, t, { { "rideCloud" }, { "rideShaken", SHAKE, 0.08 }, { "tossed", TOSS, 0.08 }, { "seated", K - 0.07, 0.09 }, { "getUp", K + 0.34, 0.2 }, { "stand", K + 0.56, 0.3 } }, mix)
			if t < K then
				local _, shake = back(t)
				local _, ph, fast = trot(t)
				mix.Waist += V(4 * math.sin(ph) * fast, 0, -14 * shake) * D
				mix.Neck += V(5 * math.sin(ph + 0.8) * fast, 22 * shake + 44 * c.sx * smooth(t / 0.3) * (1 - smooth((t - STOP) / 0.1)), 10 * shake) * D -- he looks round at the lens
				if t > SHAKE then
					mix.LArm += V(0, 0, 26 * shake) * D
					mix.RArm += V(0, 0, 26 * shake) * D
				end
			else -- where is the cloud? and he has to laugh
				local ha = math.sin(x * 46) * smooth((x - 0.18) / 0.06) * (1 - smooth((x - 0.34) / 0.08))
				mix.Neck += V(5 + 8 * ha, -50 * c.sx * smooth(x / 0.1) * (1 - smooth((x - 0.14) / 0.1))) * D
				if mix.Waist then
					mix.Waist += V(6 * ha) * D
				end
			end
			BodyPose.Apply(rig, mix, 1)
			if x > 0.32 then
				BodyPose.Ground(rig)
			end
		end,
		Pets = function(pets, t)
			for _, p in pets do -- they run in behind the cloud, from where it came
				if not p.down and p.model.Parent then
					p.down = true
					walk(c, p, if p.hand > 0 then h(17 + p.r, 0, 3 - 5 * p.i) else h(-13 - p.r, 0, -3 - 3 * p.i), p.spot, K + (if p.hand > 0 then 0.24 else 0.06) - t, h(2.6, 0, 5.8))
				end
			end
			if t >= K and not seen then
				seen = true
				for i, p in pets do
					if p.model.Parent then
						walk(c, p, nil, p.spot, 0.25, c.home.Position)
						c.pvc.SetRevealLook(p.model, c.home.Position)
						c.pvc.SetRevealPose(p.model, "hop")
						task.delay(0.35 + 0.1 * i, function()
							if p.model.Parent and not p.gone then
								c.pvc.SetRevealPose(p.model, if i % 2 == 1 then "nuzzle" else "hop", 0.4)
								State.PlaySfx("PetGreet", { Volume = 0.35, Pitch = 0.9 + 0.14 * i })
							end
						end)
					end
				end
			end
		end,
		Step = function(f, t, x)
			film = f
			State.CineWings = if f.Skipped or x > 0.55 then nil elseif t < SHAKE then "hover" else "flare"
			if x < 0.6 then
				FlightFilm.Lamp()
			end
			close.Mm = 32 - 6 * smooth((t - TOSS + 0.06) / 0.18) -- it opens as he goes up
			if x >= 0 then -- it bursts: every puff flies out of its middle, slows down in the air and fades; the large ones are gone at once, the small ones are what is left of it
				for i, o in puffs do
					o.Burst = o.Burst or o.P.Position
					local small = math.clamp((5 - o.Big) / 3, 0, 1)
					local way = (o.Burst - mid + V(0, 1.2)).Unit
					local far = (2.5 + (3.5 + 3 * (i * 0.618 % 1)) * small) * (1 - math.exp(-7 * x))
					o.P.CFrame = CFrame.new(o.Burst + way * far + V(0, 1.1 * x))
					o.Size(1 + 0.9 * (1 - math.exp(-5 * x)))
					o.Im.Rotation = o.Roll + 70 * x * (i % 3 - 1)
					o.Im.ImageTransparency = o.Clear + (1 - o.Clear) * smooth((x + 0.03) / (0.2 + 0.36 * small))
				end
				return
			end
			local base, ph, fast = trot(t)
			local cf, shake, brake = back(t)
			local flat = 0.1 * math.abs(math.cos(ph)) * fast + 0.16 * brake + 0.05 * math.abs(shake) -- its weight comes down: flat and wide
			for i, o in puffs do
				if o.At then -- the loose ones at its rim come after it
					o.P.CFrame = cf * CFrame.new(o.At * V(1 + 0.5 * flat, 1 - flat, 1 + 0.5 * flat) + V(0.2 * math.sin(9 * t + i), 0.26 * math.sin(ph * 2 + i), 0.2 * math.cos(8 * t + 2 * i)) * o.Clear * (1 + fast))
					o.Im.Rotation = o.Roll + 14 * shake
				end
			end
			mid = cf.Position
			lamp.CFrame = CFrame.new(mid + (h(0, 1, 7.5) - h(0, 0, 0)))
			for i, p in feet do
				local a = ph + (if i == 1 or i == 4 then 0 else math.pi)
				p.P.CFrame = base * CFrame.new(if i % 2 == 0 then 1.7 else -1.7, 0.55 + 0.8 * math.max(0, math.sin(a)) * fast, (if i < 3 then -1.9 else 1.9) - 1.05 * math.cos(a) * fast)
			end
			if x < 0.9 and t > puffAt then -- it sheds a little as it trots, and a lot as it shakes
				local wild = t > SHAKE and t < TOSS + 0.06
				puffAt = t + if wild then 0.04 else 0.12
				FlightFilm.Emit("Fluff", if wild then CFrame.new(cf.Position - V(0, 0.6)) else base * CFrame.new(0, 0.5, 2.6), nil, if wild then 1 else 0.6)
			end
		end,
		Done = function(pets) clear(c, pets) end,
	}
end

------------------------------------------------------------------------------------------------ 4: there he is

-- flat on his belly under them all, his face and both hands out toward the lens (his feet kick by themselves)
-- flat on the air, arms and legs wide, his face to the lens; and at the bottom of the heap
POSES.bellyDown = deg({ Waist = V(16), Neck = V(58), LArm = V(118, 0, -62), RArm = V(118, 0, 62), LElbow = V(14), RElbow = V(14), LLeg = V(-8, 0, -20), RLeg = V(-8, 0, 20), LKnee = V(-12), RKnee = V(-12) })
POSES.heapUnder = deg({ Waist = V(10), Neck = V(66), LArm = V(160, 0, -34), RArm = V(160, 0, 34), LElbow = V(8), RElbow = V(8), LLeg = V(-4, 0, -8), RLeg = V(-4, 0, 8), LKnee = V(-8), RKnee = V(-8) }) -- (his feet up, they stuck in the one on his back)

HomeWays[4] = function(c)
	local K, L, h, stand, smooth, State = c.K, c.L, c.h, c.stand, c.smooth, FlightFilm.State
	local OFF = 0.46 -- after the catch they let him up
	local CAUGHT, DOWN = 3.1, 0.22 -- studs over the lawn they catch him at K, and the seconds they take to go down with him
	local film, stage, hopAt = nil, 0, 0
	local order, top, home = nil, nil, false -- all but the smallest, by size; the smallest; it is in its place
	local mix = {}
	local shadow, dot = block(V(1, 0.05, 1), Color3.new(0, 0, 0)), Instance.new("Decal") -- soft at its edge, as the pets' own
	dot.Texture, dot.Color3, dot.Face, dot.Parent = FXKit.T.glow or "", Color3.new(0, 0, 0), Enum.NormalId.Top, shadow
	shadow.Transparency = 1
	local wings, dark = wingShadow(h(0, -40, 0))
	shine(h(-1, 5.5, 8))

	-- the lens lies between blades of grass
	local blades = {}
	for i = 1, if FXKit.DeviceScale < 1 then 12 else 20 do
		local side = if i % 2 == 0 then 1 else -1
		local out = 0.7 + 3.2 * math.random() ^ 0.8
		local tall = 1.5 + 0.7 * out + 0.7 * math.random()
		local p = block(V(0.1, tall, 0.34 + 0.12 * math.random()), RGB(74, 170, 66):Lerp(RGB(150, 222, 104), math.random()))
		p.Shape = Enum.PartType.Wedge
		blades[i] = { Part = p, Tall = tall, Late = math.random() * 6, Lean = -side * (4 + 12 * math.random()), At = CFrame.new(h(0.9 + side * out, -0.1, 12.9 - 1.6 * math.random())) * CFrame.Angles(0, math.pi / 2 + 0.7 * (math.random() - 0.5), 0) }
	end

	local function him(t)
		local s, x = math.max(K - t, 0), t - K
		local flat = 1 - smooth((x - OFF) / 0.2)
		local turn = CFrame.Angles(0, -math.pi * c.sx * (1 - smooth((x - OFF - 0.06) / (L - K - 0.12 - OFF))), 0)
		local low = h(0, 0.7 + (CAUGHT - 0.7) * (1 - c.out(x / DOWN)) + 64 * s + 34 * s * s, -0.4)
		return CFrame.new(low:Lerp(c.home.Position, 1 - flat)) * c.home.Rotation * turn * CFrame.Angles(-math.pi / 2 * flat, 0, 0)
	end
	-- where each of them waits, and where it is when they have him: the two largest to both sides, then one at each side of the
	-- lens with its back to it, the smallest behind, its face to the lens. The largest press close to his face, the others jump on his back
	local function sort(pets)
		order = table.clone(pets)
		table.sort(order, function(a, b)
			return a.r > b.r
		end)
		top = table.remove(order)
		top.Ring, top.From, top.On = h(-1.2, 0, -5.6 - top.r), h(-9, 0, -17), h(0, 1.85, -0.6 - top.r)
		local last = -0.3 - 2 * top.r
		for i, p in order do
			local side = if i % 2 == 1 then 1 else -1
			if i < 3 then
				local wide = 5 + p.r
				p.Ring, p.From = h(side * wide, 0, -0.15 * wide), h(side * (13 + p.r), 0, -1)
				p.Heap = h(side * (1.8 + 0.6 * math.max(0, p.tall - 2.6) + p.r), 0, 1.2) -- the taller the farther out: his wings go up between them
			else
				p.Ring, p.From = h(side * 5.6, 0, 5 + p.r), h(side * (4.4 + p.r), 0, 17 + p.r)
				last -= p.r
				p.On = h(0, 0.95, last)
				last -= p.r
			end
		end
	end

	local function grass()
		return h(0.9, 5, 16):Lerp(h(0.7, 2.4, 14.4), smooth(film.T / K))
	end
	local HEAP = K - 0.14 -- the whole catch is in one picture
	local round = nil
	local function wide() -- the larger the pet on his back, the farther off: it is whole in the picture
		return if top then math.max(0, top.tall - 2.6) else 0
	end
	local function heap(u)
		local big = wide()
		return h(-2.2 - 0.2 * big, 1.5 + 0.1 * big, 10.6 + 1.2 * big):Lerp(h(-1.4 - 0.2 * big, 1.6 + 0.1 * big, 8.6 + 1.2 * big), u or (film.T - HEAP) / (K + OFF - HEAP))
	end
	local function heapLook()
		return h(0, 2.3 + 0.35 * wide(), 0)
	end

	local cues = {}
	sfx(cues, 0.62, "PetGreet", { Volume = 0.4 })
	sfx(cues, 0.8, "PetGreet", { Volume = 0.4, Pitch = 1.2 })
	sfx(cues, 0.7, "DiveWhoosh", { Volume = 0.8 })
	sfx(cues, K - 0.34, "Hush", { For = 0.3, To = 0.08 })
	sfx(cues, K, "PetJoy", { Volume = 0.6 })
	sfx(cues, K + DOWN - 0.12, "LandingBoom", { Volume = 0.7 })
	table.insert(cues, { At = K + DOWN - 0.12, Shake = { 1, 0.3 } })
	act(cues, K + DOWN - 0.12, function() FlightFilm.Emit("HomeDust", c.home * CFrame.new(0, 0.6 - stand, 0), nil, 1) end)
	sfx(cues, K + 0.24, "FeatherFlutter", { Volume = 0.7 })
	sfx(cues, K + OFF + 0.06, "WingUnfurl", { Volume = 0.7 })

	return {
		Cues = cues,
		Shots = {
			{ At = 0, Cam = grass, Look = function() return h(0.1, 0.9 + 2 * smooth(film.T / K), 0) end, Mm = { 23, 26 }, Hand = 0.2, Ease = "Linear", Grade = WARM },
			{ At = HEAP, Cam = function() return heap() end, Look = heapLook, Mm = { 21, 23 }, Hand = 0.3, Ease = "Linear" },
			{ At = K + OFF, Cam = function()
				round = round or rise(c, K + OFF, { heap(1), h(-3, 3.8, 11.6 + 0.6 * wide()), c.Behind })
				return round(film.T)
			end, Look = function()
				return heapLook():Lerp(c.Ahead, smooth((film.T - K - OFF) / (L - 0.12 - K - OFF)))
			end, Mm = { 23, 17.1 }, Ease = "InOut", Grade = { In = 0.8 } },
		},
		Him = him,
		Body = function(rig, _t, x)
			chain(c, rig, x, { { "bellyDown" }, { "heapUnder", 0.02, DOWN }, { "getUp", OFF, 0.16 }, { "chestOut", OFF + 0.18, 0.15 }, { "stand", OFF + 0.33, 0.2 } }, mix)
			if x > DOWN and x < OFF then
				local kick = 34 * math.sin(x * 34) * smooth((x - DOWN) / 0.06)
				mix.LKnee += V(kick - 34) * D
				mix.RKnee += V(-kick - 34) * D
				mix.Neck += V(7 * math.sin(x * 26), 9 * math.sin(x * 17)) * D
			end
			BodyPose.Apply(rig, mix, 1)
			if x > OFF + 0.2 then
				BodyPose.Ground(rig)
			end
		end,
		Pets = function(pets, t, left)
			local x = t - K
			if not order then
				if left > 0 or #pets == 0 then
					return
				end
				sort(pets) -- they run in from outside the picture; the smallest past the lens
				for _, p in pets do
					walk(c, p, p.From, p.Ring, 1.06 - t, h(0, 0, 0))
				end
			end
			if stage == 0 and t > 1.06 then
				stage = 1
				for _, p in pets do
					c.pvc.SetRevealPose(p.model, "perk", 0.12)
					c.pvc.SetRevealLook(p.model, h(0, 46, 0))
				end
			elseif stage == 1 and x > -0.12 then -- they jump at him as he comes
				stage = 2
				for _, p in pets do
					c.pvc.SetRevealLook(p.model, nil)
				end
				for _, p in order do
					if p.Heap then
						c.pvc.SetRevealPose(p.model, "nuzzle", 0.15)
						walk(c, p, nil, p.Heap, 0.2, h(0, 0, 1.2))
					end
				end
			elseif stage == 2 and x > OFF - 0.08 then
				stage = 3
				for _, p in pets do -- and each to its place in the last picture
					p.down = not p.On -- those on his back are down when they have jumped off
					c.pvc.SetRevealPose(p.model, "stand", 0.2)
				end
				for _, p in order do
					if p.Heap then
						walk(c, p, nil, p.spot, 0.36, c.home.Position)
					end
				end
			end
			if stage == 1 and t > hopAt then -- up and down before he comes
				hopAt = t + 0.1
				c.pvc.SetRevealPose(pets[math.random(#pets)].model, "hop")
			end
			if stage >= 2 and not home then -- the small ones jump on his back, up and down there, and off again
				for i, p in pets do
					if p.On then
						local late = if p == top then 0 else 0.07
						local up, off = math.clamp((x + 0.14 - late) / 0.2, 0, 1), math.clamp((x - OFF + 0.08) / 0.3, 0, 1)
						local back = p.On + V(0, him(t).Position.Y - h(0, 0.7, 0).Y) -- his back, wherever it is: they land on it in the air and go down with it
						local at = p.Ring:Lerp(if off > 0 then p.On else back, up):Lerp(p.spot, off) + V(0, 9 * up * (1 - up) + 7 * off * (1 - off) + (if up >= 1 and off <= 0 then (if p == top then 0.4 else 1.5) * math.abs(math.sin(x * 15 + 1.6 * i)) else 0))
						local to = (if off > 0 then c.home.Position else h(0, 0, 40)) - at
						c.pvc.MoveRevealPet(p.model, CFrame.lookAt(at, at + to * V(1, 0, 1)), true)
						p.down = off >= 1
						home = p.down
					end
				end
			end
		end,
		Step = function(f, t, x)
			film = f
			State.CineWings = if f.Skipped or x > OFF + 0.4 then nil elseif x > 0.05 and x < OFF + 0.1 then "ride" else "flare"
			local d = math.max((4.6 + 4 * math.clamp(t / K, 0, 1) ^ 2) * (1 - smooth(x / 0.12)), 0.05)
			local off = f.Skipped or x > 0.12
			shadow.Size, wings.Size = V(0.5 * d, 0.05, 0.5 * d), V(1.3 * d, 0.05, 2 * d) -- drawn out along the lens' look, which is flat
			local see = if off then 0 else 0.4 + 0.25 * smooth(t / K)
			dot.Transparency = 1 - math.min(1.3 * see, 1)
			dark.Transparency = 1 - see * smooth((t - 0.15) / 0.4) -- the wings come out of the dot: their picture is a little late
			shadow.CFrame = CFrame.new(h(0, 0.09, 0))
			wings.CFrame = CFrame.lookAlong(h(0, 0.06, 0), h(0, 0, -1) - h(0, 0, 0))
			local blast = 46 * smooth(x / 0.06) * math.exp(-5 * math.max(x, 0)) -- his landing presses them down
			for _, q in blades do
				q.Part.Transparency = if t < HEAP then 0 else 1 -- the next picture's lens may stand behind them
				q.Part.CFrame = q.At * CFrame.Angles((q.Lean + 5 * math.sin(3.4 * t + q.Late)) * D, 0, -blast * D) * CFrame.new(0, q.Tall / 2, 0)
			end
		end,
		Done = function(pets) clear(c, pets) end,
	}
end

return HomeWays
