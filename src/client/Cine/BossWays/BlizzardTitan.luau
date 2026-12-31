--!nocheck
-- Cine/BossWays/BlizzardTitan (docs/BOSS_REVEALS.md): a glacier in a white storm, blue-black with violet light. Its sign is a fist of ice as large as a house, frozen in. 3 The fist opens
-- finger by finger, and from it a crack runs through the wall of the glacier: an arm, a shoulder, a crown, a face; its eyes light up in there. 4 One hand after the other comes out of a
-- crevasse and claws into the ice before us, then a crown and two eyes rise between them. 5 It heaves itself out on its hands. Everything is heavy: it moves in blows, and every blow is
-- followed by a stillness. Its home is a throne of ice over the storm. Models: tools/art/boss_sets/BlizzardTitan.py, skies: tools/boss_skies/BlizzardTitan.py
local Flight = script.Parent.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent.Parent:WaitForChild("Sets"))
local Stage = require(script.Parent.Parent:WaitForChild("BossStage"))

local TX = FXKit.T
local V, CF, ANG, RGB, rad, PI = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB, math.rad, math.pi
local smooth, span = Sets.Smooth, Sets.Span
local UP, WHITE = Vector3.yAxis, Color3.new(1, 1, 1)
local INSIDE = Stage.INSIDE

local LIGHT, HIGH, PALE = RGB(176, 108, 255), RGB(112, 130, 255), RGB(232, 218, 255)
local BURN = 0.6
local NEON = RGB(106, 65, 158) -- the same violet as a neon part has to have it
local ICE = { RGB(196, 208, 240), RGB(84, 106, 184), RGB(52, 66, 134) }
local WALL = V(6, -2, -74) -- where the front of the glacier stands
local HOLE = V(0, 0, -72) -- where it breaks out
local HANDS = { V(-64, 5, -34), V(64, 5, -34) } -- where its hands hold on as it heaves itself out: the one on the left of the picture, the one on the right
local REST = { V(-78, 57, 25), V(78, 57, 25) } -- and where they lie at home, on the arms of its throne
local SNOW = RGB(222, 226, 252)
local EYES = { { 9, 17 }, { -14, 16 }, { -28, 9 }, { 3, 15 }, { 7, 13 }, { 14, 10 } } -- where the hole of light stands in each picture, painted 20 degrees over -Z: behind the fist, beside the wall, behind its crown
local STAND = V(11, 0, 29)
local FINGERS = { "Little", "Ring", "Middle", "Index", "Thumb" } -- in this order the fist opens
local CRACKS = 25 -- pieces of light in the wall, from the hand to the other side
local PLATES = { { 48, 46, 5.05, -1 }, { 82, 96, 5.38, 1 }, { 168, 146, 5.62, 1 }, { 176, 84, 5.78, 1 } } -- sheets that fall off it: x, y on the wall, when, which way they turn

-- how far something has been struck home: it speeds up all the way and then stands
local function blow(T, from, to)
	return span(T, from, to) ^ 2.4
end

local function tint(list, color) -- (not Sets.Paint: w.Show leaves a word in the list)
	for _, p in ipairs(list) do
		p.Color = color
	end
end

local function build(w, S, home)
	table.insert(S.out, w.Prop("BlizzardTitanIce", CF()))
	S.ice = S.out[#S.out]
	S.rim = w.Prop("BlizzardTitanRim", CF(HOLE))
	S.wall = w.Prop("BlizzardTitanWall", CF(WALL))
	S.cracks = {}
	for i = 1, CRACKS do
		S.cracks[i] = Sets.Parts(S.wall, string.format("GlowC%02d", i))
	end
	S.stare = Sets.Parts(S.wall, "GlowGaze")
	S.plates = {}
	for i, q in PLATES do
		S.plates[i] = w.Prop("BlizzardTitanPlate", CF(), 0.6)
	end
	S.edge = w.Prop("BlizzardTitanEdge", CF(INSIDE))
	S.split = Sets.Parts(S.edge, "GlowSplit")
	for _, list in S.sign.list do -- or the sun would shine into the shut hand
		for _, p in ipairs(list) do
			p.CastShadow = true
		end
	end
	S.hands = { Stage.Puppet(w, "BlizzardTitanHand"), Stage.Puppet(w, "BlizzardTitanSign") } -- (the second is the same mesh as the fist, but the fist has gone by then)
	local plain = Instance.new("Part") -- beyond the glacier a plain of snow
	plain.Name, plain.Size, plain.CFrame, plain.Color, plain.Material = "Plain", V(2040, 1, 2040), w.Space * CF(0, -5, -500), RGB(120, 130, 186), Enum.Material.SmoothPlastic
	plain.Anchored, plain.CanCollide, plain.CanQuery, plain.CanTouch, plain.CastShadow, plain.Parent = true, false, false, false, false, w.Folder
	table.insert(S.out, plain)
	-- the storm on the ground: sheets of snow that shoot past low over the ice, from the left to the right and a little toward us
	S.drift = {}
	for i = 1, if S.few then 4 else 7 do
		local z, y = 78 - 30 * i, 1 + 2 * (i % 3)
		local r = Stage.Stream(w, { Tex = Stage.SPRAY, Tile = 90 + 20 * (i % 3), Speed = 2.6 + 0.5 * (i % 4), W0 = 7 + 3 * (i % 3), W1 = 13 + 4 * (i % 3), Segments = 12, Glow = 0.25, Color = ColorSequence.new(RGB(176, 184, 232), RGB(120, 128, 204)), Fade = { 0, 1, 0.2, 0.55, 0.8, 0.65, 1, 1 } })
		r.At(V(-260, y, z - 40), V(-90, y + 4, z - 20), V(90, y, z + 14), V(260, y + 6, z + 40))
		S.drift[i] = r
	end
	S.snow = { Stage.Splash(w, if S.few then 6 else 10, { Color = SNOW }), Stage.Splash(w, if S.few then 5 else 8, { Color = SNOW }) }
	S.throw = Stage.Spray(w, 10, RGB(226, 230, 252), RGB(160, 168, 226))
	-- its home
	Sets.Paint(Sets.Parts(home("BlizzardTitanHall", CF()), "GlowSeam"), RGB(84, 48, 140))
	Sets.Paint(Sets.Parts(home("BlizzardTitanThrone", CF()), "GlowVein"), RGB(100, 62, 152))
	for i, q in { { 206, -60, 1.15 }, { 216, 14, 0.9 }, { 168, 78, 0.5 } } do
		for _, side in { -1, 1 } do
			Sets.Paint(Sets.Parts(home("BlizzardTitanSpire", CF(q[1] * side, 0, q[2]) * ANG(0, -0.7 * side, 0), q[3]), "GlowVein"), RGB(84, 54, 134))
		end
	end
	home("BlizzardTitanPlate", CF(-31, 5.2, 72) * ANG(PI / 2, 0, 0.4), 0.62) -- a block of ice for him: from down there one would not see him on the floor
	S.motes = w.Emitter(CF(Stage.HIGH + V(0, 50, -10)), V(190, 100, 170), { tex = TX.twinkle or TX.glow, book = if TX.twinkle then "loop" else nil, rate = 30, life = NumberRange.new(1.4, 2.6), size = FXKit.seq({ 0, 5, 0 }, 3), alpha = FXKit.fade(0, 0.2, 0.7),
		speed = NumberRange.new(0.5, 2), color = ColorSequence.new(PALE), light = 1 })
end

-- an arm that holds on: turns for the shoulder and the elbow, so that its palm stays on `at` (world) wherever the body goes; k = how large it is
local function hold(boss, side, body, at, k)
	local arm, fore, mark = "Arm" .. side, "Fore" .. side, boss.mark["Hand" .. side][2]
	local u, v = (boss.at[fore] - boss.at[arm]) * k, (mark - boss.at[fore]) * k
	local a, b = u.Magnitude, v.Magnitude
	local from = (boss.at[arm] - boss.at.Body) * k
	local way = body:PointToObjectSpace(at) - from
	local d = math.clamp(way.Magnitude, math.abs(a - b) + 0.5, a + b - 0.5)
	way = way.Unit
	local x = (a * a - b * b + d * d) / (2 * d)
	local out = V(if side == "L" then -1 else 1, 0.5, 0.5) -- its elbow points out, up and back
	out = (out - way * out:Dot(way)).Unit
	local elbow = way * x + out * math.sqrt(math.max(a * a - x * x, 0))
	local function basis(along, near) -- a frame from the way a bone runs and a side of it
		local z = (near - along.Unit * near:Dot(along.Unit)).Unit
		return CFrame.fromMatrix(Vector3.zero, along.Unit:Cross(z), along.Unit, z)
	end
	local first = basis(elbow, out) * basis(u, V(0, 1, 0)):Inverse()
	local second = basis(way * d - elbow, V(0, 0.6, 1)) * basis(v, V(0, 0, 1)):Inverse() -- the back of its hand up
	return first, first:Inverse() * second
end

return Stage.New({
	Id = "BlizzardTitan",
	Light = LIGHT, High = HIGH, Pale = PALE, EyeLight = RGB(214, 170, 255), LampColor = RGB(186, 178, 255), White = RGB(226, 214, 255), Dark = RGB(20, 20, 58),
	Folding = true, Burn = BURN, Dim = { 0.66, 0.78 },
	-- its own seconds: the fist opens, the crack sets off and has come to its eyes; both hands strike, the head comes up
	Times = { open = 4.12, crack = 4.72, gaze = 5.92, one = 6.66, two = 7.06, brow = 7.2, let = 8.6 },
	Stills = { 1.6, 3.9, 6.15, 7.7, 8.8, 9.9, 13 },
	Sign = { Top = V(0, 53, 6), Spark = 22, Tips = { V(-16, 48, 16), V(-5, 52, 16), V(7, 51, 16), V(17, 46, 16), V(4, 26, 26) }, At = V(0, -27, 0), Fire = V(0, 32, 18), Behind = V(0, 14, -30) },
	Stand = STAND,
	Sky = { "121782257975123", "98468028466078", "96318899694293", "125324672821347", "87129554543537", "121474733549619" }, -- Bk Dn Ft Lf Rt Up
	GreySky = { "124725641301654", "132965005213801", "135053220014314", "124154933004681", "116407816259206", "81806415572862" },
	HomeSky = { "74659435783731", "88827627107948", "137145780286779", "100641834939210", "123031982273901", "95891515893692" },
	EyeAt = function(T, shot)
		return Stage.Toward(EYES[shot][1] + 1.2 * T, EYES[shot][2] + 14) -- (its rays come from a little higher)
	end,
	SkyTurn = function(_, T, shot)
		local q = EYES[shot]
		return ANG(0, -rad(q[1] + 1.2 * T), 0) * ANG(rad(q[2] - 20), 0, 0)
	end,
	Suns = { { 15.4, -30, 1.2 }, { 15.4, -30, 1.2 }, { 14.6, 40, 1.7 }, { 14.6, 46, 1.5 }, { 15.2, 10, 1.9 }, { 9.4, 58, 1.7 } },
	Storm = { ClockTime = 10.6, Brightness = 1.4, ExposureCompensation = 0, FogEnd = 9000, Ambient = RGB(78, 80, 140), OutdoorAmbient = RGB(90, 94, 160), AtmosphereDensity = 0.27, AtmosphereColor = RGB(136, 144, 210), AtmosphereDecay = RGB(80, 86, 160) },
	Hall = { ClockTime = 11, Brightness = 1.7, ExposureCompensation = 0, FogEnd = 9000, Ambient = RGB(104, 98, 170), OutdoorAmbient = RGB(116, 108, 184), AtmosphereDensity = 0.22, AtmosphereColor = RGB(190, 170, 250), AtmosphereDecay = RGB(80, 60, 160) },
	Mist = RGB(120, 128, 196), MistMuch = 0.5, MistSpeed = 64,
	Grade = { Tint = RGB(240, 240, 255), Contrast = 0.17, Saturation = -0.2, Brightness = -0.05, In = 0.05 },
	Air = function() -- snow, driven flat
		return { tex = TX.line or TX.streak, Box = V(170, 70, 130), rate = 130, life = NumberRange.new(0.45, 0.75), size = FXKit.seq({ 1.8, 3 }, 0.6), alpha = FXKit.fade(0.35, 0.12, 0.7), speed = NumberRange.new(2, 6), accel = V(300, -30, 60),
			orient = Enum.ParticleOrientation.VelocityParallel, light = 0.35, color = ColorSequence.new(RGB(226, 232, 255)) }
	end,
	HomeAir = function() -- up there it only sinks
		return { tex = TX.glow, Box = V(140, 80, 120), rate = 30, life = NumberRange.new(3, 5), size = FXKit.seq({ 0.4, 0.6, 0.4 }, 0.3), alpha = FXKit.fade(0.15, 0.2, 0.6), speed = NumberRange.new(0.5, 2), accel = V(0, -1.4, 0), light = 0.7, color = ColorSequence.new(RGB(240, 236, 255)) }
	end,
	Build = build,
	Sounds = { voice = "VoiceBear", wake = "CrystalGrow" },
	VoicePitch = 0.5,

	Rim = "Body", RimWide = 1.3,
	Drips = { "HandL", "HandR", "Tip1", "Tip5" },
	Floaters = { Color = RGB(236, 232, 255), Rise = -1 },
	Wind = V(90, -8, 10), Depth = { [4] = 92 }, ShaftMuch = 0.36, Banks = { { 0.7, 0.4, 0.28, 0.34 } },
	EyeSize = 13,
	Lens = { From = V(-30, 5, 62), To = V(-24, 7, 52), Sky = 16 },
	Gape = 14,
	Maw = V(0, -10, -6),
	Stroke = { From = V(-60, 400, -120), To = { "Tip3", "Tip2", "Tip4", "Tip1", "Tip5" } },
	Home = { At = V(0, 22, -6), Him = V(-31, 9.6, 72), HimTurn = -16 },
	Poses = {
		rise = { Body = { 14 }, Head = { -10 }, Jaw = { 4 } },
		struck = { Body = { 4 }, Head = { 6 }, Jaw = { 6 }, ArmL = { 0, -8, -4 }, ArmR = { 0, 8, 4 } },
		roar = { Body = { -5 }, Head = { -16 }, Jaw = { 30 }, ArmL = { 0, -16, -10 }, ArmR = { 0, 16, 10 } },
		gulp = { Body = { 8 }, Head = { -10 }, Jaw = { 34 }, ArmL = { 0, -10, -8 }, ArmR = { 0, 10, 8 } },
		home = { Body = { 2 }, Head = { 7 }, Jaw = { 0 }, ArmL = { 0, 0, 0 }, ArmR = { 0, 0, 0 } },
	},
	Breath = function(m)
		local b, spin = m.breath, 40 * m.T
		return {
			Body = { -0.8 * b, 0.8 * m.tremble }, Head = { 1.2 * b, 0, 1.5 * m.tremble }, Jaw = { if m.home then 2 + 2 * b else 0 }, ArmL = { 0, 1.5 * b, 1.6 * b }, ArmR = { 0, -1.5 * b, -1.6 * b }, ForeL = { 0, 0, -1.4 * b }, ForeR = { 0, 0, 1.4 * b },
			StormA = { 0, 0, spin }, StormB = { 0, 0, -1.3 * spin }, StormC = { 0, 0, 1.6 * spin }, StormD = { 0, 0, -0.8 * spin }, Blocks = { 0, 0, 0.7 * spin },
		}
	end,
	Root = function(w, T, shot, K) -- two heaves with a rest between them
		local up = 0.56 * smooth(span(T, K.rise - 0.05, K.rise + 0.42)) + 0.44 * smooth(span(T, K.rise + 0.55, K.let + 0.2))
		return CF(HOLE + V(0, -104 + 74 * up, 0)) * ANG(0, PI - (if shot == 5 then 0 else 0.1), 0)
	end,
	Limbs = function(w, T, shot, K, turns, root, k) -- its hands stay where they hold on; then it lets go and throws them up. At home they lie on its throne
		if shot == 6 then
			return
		end
		local boss = w.boss
		local body = root * CF(boss.at.Body * k) * (turns.Body or CFrame.identity)
		local free = if shot == 7 then 0 else smooth(span(T, K.let, K.strike + 0.05))
		for i, side in { "R", "L" } do -- (it looks at us: its right hand is on the left)
			local arm, fore = hold(boss, side, body, w.Space * (if shot == 7 then Stage.HIGH + REST[i] else HANDS[i] + V(0, 60 * free, 0)), k)
			turns["Arm" .. side] = arm:Lerp(turns["Arm" .. side] or CFrame.identity, free)
			turns["Fore" .. side] = fore:Lerp(turns["Fore" .. side] or CFrame.identity, free)
		end
	end,

	Shots = function(w, K)
		return {
			-- wide, low over the ice: the fist, he at its foot; close under it, the light between its fingers
			{ Cam = { V(-32, 3.8, 160), V(-20, 4.4, 122) }, Look = { V(10, 33, 0), V(8, 30, 0) }, Mm = { 21, 21.5 }, Hand = 0.2, Ease = "Out" },
			{ Cam = { V(17, 5, 68), V(15, 5.6, 61) }, Look = { V(1, 26, 10), V(1, 27, 10) }, Mm = { 20, 21 }, Roll = { 3, 1 }, Hand = 0.14 },
			-- from the hand along the crack to its face
			{ Cam = { V(-26, 6, 84), V(50, 8, 76) }, Look = function()
				local u = smooth(span(w.now or 0, K.crack - 0.05, K.gaze - 0.1))
				return w.Space * (V(4, 40, 0):Lerp(V(118, 82, WALL.Z), u))
			end, Mm = { 18, 19 }, Hand = 0.3, Ease = "InOut" },
			-- at the edge of the crevasse, on the ice
			{ Cam = { INSIDE + V(-6, 17, 82), INSIDE + V(-2, 15.5, 74) }, Look = { INSIDE + V(4, 17, -10), INSIDE + V(0, 18, -20) }, Mm = { 17, 17.5 }, Hand = 0.3, Ease = "Out" },
			{ Cam = { V(-10, 3, 86), V(-8, 3.4, 76) }, Look = { V(0, 26, -72), V(0, 50, -72) }, Mm = { 18, 18.5 }, Hand = 0.5, Ease = "Out" },
		}
	end,

	Cues = function(w, K, cue, sound)
		local FX = w.FX
		local function chunks(at, n, r, speed, size, life)
			FX.Chunks({ At = w.Space * at, N = n, R = r, Dir = UP, Spread = 0.9, Speed = speed, Size = size, Life = life, G = 80, Near = 9, Colors = ICE })
		end
		sound(0, "WindLoop", 0.4)
		sound(1.3, "StormGust", 0.45, 0.7)
		sound(K.wake + 0.45, "IceCrack", 0.35, 0.8)
		for i = 1, #FINGERS do -- a crack for each finger
			cue(K.open + 0.11 * (i - 1), { Sfx = "IceCrack", Opts = { Volume = 0.45, Pitch = 0.7 + 0.06 * i }, Shake = { 0.25, 0.2 }, Do = function()
				chunks(V(-16 + 7 * i, 44, 16), 5, 5, 22, { 0.8, 2.6 }, 1.1)
			end })
		end
		sound(K.crack, "GlassCrash", 0.3, 0.55)
		sound(K.crack + 0.05, "StoneRise", 0.45, 0.6)
		for i, q in PLATES do
			cue(q[3], { Sfx = "IceCrack", Opts = { Volume = 0.5, Pitch = 0.6 }, Shake = { 0.35, 0.3 }, Do = function()
				chunks(WALL + V(q[1], q[2], 14), 9, 10, 26, { 1.5, 5 }, 1.3)
			end })
		end
		sound(K.gaze, "EyeOpen", 0.45, 0.6)
		sound(K.gaze + 0.05, "MonsterBreath", 1.6, 0.5)
		sound(K.one - 0.24, "WhooshBig", 0.4, 0.6)
		for i, at in { K.one, K.two } do
			cue(at, { Sfx = "HitCrater", Opts = { Volume = 0.8, Pitch = 0.7 - 0.06 * i }, Shake = { 1.5, 0.45 }, Do = function()
				chunks(INSIDE + V(if i == 1 then 46 else -46, 4, 26), 16, 18, 46, { 1.2, 4.5 }, 1)
			end })
			sound(at + 0.03, "SnowBurst", 0.5, 0.7)
		end
		cue(K.rise, { Sfx = "IceBurst", Opts = { Volume = 0.7, Pitch = 0.6 }, Shake = { 1.4, 0.7 }, Do = function()
			chunks(HOLE + V(0, 4, 34), 34, 44, 74, { 2, 8 }, 1.6)
		end })
		cue(K.rise + 0.6, { Sfx = "HitBoom", Opts = { Volume = 0.45, Pitch = 0.7 }, Shake = { 0.9, 0.4 }, Do = function()
			chunks(HOLE + V(0, 4, 40), 14, 50, 50, { 2, 6 }, 1.3)
		end })
		sound(K.rise + 0.1, "RockDebris", 0.5, 0.6)
	end,

	Him = function(w, T, shot, K)
		if shot == 3 then -- he backs away from the hand
			return CF(STAND + V(5, 0, 15) * (1 - math.exp(-4 * math.max(T - K.light, 0)))), if T > K.crack + 0.4 then WALL + V(128, 90, 0) else V(0, 50, 0)
		elseif shot == 4 then
			return CF(INSIDE + V(16, 1.5, 42 + 3 * smooth(span(T, K.two, K.two + 0.3)))), INSIDE + V(0, 24, -30)
		elseif shot >= 5 then
			return CF(20, 0, 34), HOLE + V(0, 80, 0)
		end
		return nil
	end,

	Step = function(w, T, shot, K)
		local S = w.Set
		w.Show({ S.wall }, shot == 3)
		w.Show({ S.edge }, shot == 4)
		w.Show({ S.rim }, shot == 5 or shot == 6)
		S.motes.Enabled = shot == 7 and not w.Calm
		if (shot >= 5) ~= S.moved then -- where the fist stood the ice is broken up; for 5 and 6 the glacier lies under the hole
			S.moved = shot >= 5
			S.ice:PivotTo(w.Space * CF(if S.moved then V(0, 0, -58) else Vector3.zero))
		end
		for _, r in S.drift do
			r.x.Enabled = shot ~= 4 and shot ~= 7
		end
		-- the crack: piece after piece, each white as it opens
		local head = 1 + (CRACKS + 1) * span(T, K.crack, K.gaze)
		for i, list in S.cracks do
			local age = head - i
			w.Show(list, shot == 3 and age > 0)
			if age > 0 then
				tint(list, NEON:Lerp(WHITE, math.clamp(1 - age / 4, 0, 1) * 0.75))
			end
		end
		local eye = smooth(span(T, K.gaze, K.gaze + 0.14))
		w.Show(S.stare, shot == 3 and eye > 0)
		tint(S.stare, RGB(150, 120, 200):Lerp(WHITE, 0.8 * (1 - span(T, K.gaze, K.gaze + 0.4))))
		for i, q in PLATES do -- what falls off it
			local t = T - q[3]
			w.Show({ S.plates[i] }, shot == 3 and t > -0.4)
			local loose = math.max(t, 0)
			S.plates[i]:PivotTo(w.Space * CF(WALL + V(q[1] + 5 * q[4] * loose, q[2] - 46 * loose * loose, 11 + 16 * loose)) * ANG(-0.9 * loose, 0, 0.3 * q[4] + 0.9 * q[4] * loose))
		end
		tint(S.split, NEON:Lerp(WHITE, 0.6 * (1 - span(T, K.one, K.one + 0.3))))
		w.Show(S.split, shot == 4 and T >= K.one)
		-- walls of snow: off the fist as it opens, where its hands strike, round the hole
		local a, b = S.snow[1], S.snow[2]
		if shot == 3 then
			a.Play(T, K.open + 0.05, V(0, 20, 14), 16, 48)
			b.Play(T, PLATES[2][3] + 0.35, WALL + V(100, 0, 30), 40, 60)
		elseif shot == 4 then
			a.Play(T, K.one, INSIDE + V(46, 2, 18), 26, 50)
			b.Play(T, K.two, INSIDE + V(-46, 2, 18), 26, 50)
		elseif shot == 5 or shot == 6 then
			a.Play(T, K.rise - 0.08, HOLE + V(0, 0, 0), 96, 170)
			b.Play(T, K.rise + 0.55, HOLE + V(0, 0, 10), 104, 116)
		else
			a.Play(-9, 0, UP, 1, 1)
			b.Play(-9, 0, UP, 1, 1)
		end
		if shot == 4 then
			S.throw(1, 5, INSIDE + V(46, 3, 14), 17, 26 * smooth(span(T, K.one - 0.02, K.one + 0.1)) * (1 - span(T, K.one + 0.1, K.one + 0.6)), true)
			S.throw(6, 5, INSIDE + V(-46, 3, 14), 17, 26 * smooth(span(T, K.two - 0.02, K.two + 0.1)) * (1 - span(T, K.two + 0.1, K.two + 0.6)), true)
		elseif shot == 5 or shot == 6 then
			S.throw(1, 10, HOLE, 54, 52 * smooth(span(T, K.rise - 0.1, K.rise + 0.25)) * (1 - 0.94 * smooth(span(T, K.rise + 0.5, K.bolt + 0.2))), true)
		else
			S.throw(1, 10, Vector3.zero, 1, 0, false)
		end
	end,

	Late = function(w, T, shot, K, lens)
		local S = w.Set
		-- the fist: it trembles as its light wakes, then lets go of the light, finger by finger
		S.sign.Only(shot <= 3)
		if shot <= 3 then
			local shiver = if w.Calm then 0 else smooth(span(T, K.wake + 0.3, K.open)) * (1 - span(T, K.open, K.open + 0.3)) * math.sin(46 * T)
			local bends = {}
			for i, name in FINGERS do
				local t = T - K.open - 0.11 * (i - 1)
				local u = if t <= 0 then 0.02 * math.max(shiver, 0) else math.min(smooth(span(t, 0, 0.2)) * 0.96 + 0.1 * Stage.Swing(t - 0.2, 14, 5), 1)
				for k = 0, 2 do
					bends[name .. k] = u
				end
			end
			local turns = S.sign.Fold(bends)
			local opened = smooth(span(T, K.open, K.open + 0.6))
			turns.Palm = ANG(rad(0.5 * shiver - 7 * opened), 0, rad(0.4 * shiver))
			S.sign.Stand(w.Space * CF(V(0, -27, 0)) * ANG(0, 0.2, 0), turns, 1.35)
			local grip = S.sign.frame.GripGlow -- the light it held fills the fist; as that opens it sinks into the palm and runs on into the wall
			if T < K.crack then
				S.sign.Hang("GripGlow", grip, 1.35 * (1 - 0.98 * smooth(span(T, K.open + 0.15, K.crack))))
			end
			S.sign.Show("GripGlow", T < K.crack)
			S.sign.Light(0, 0, 0.16 + (BURN + 0.1 - 0.16) * w.wake * w.beat)
		end
		-- its hands: out of the dark, over, and down with all their weight; then the fingers dig in
		for i, h in S.hands do
			h.Only(shot == 4)
			if shot == 4 then
				local side, at = if i == 2 then 1 else -1, if i == 2 then K.one else K.two
				local up, down = smooth(span(T, at - 0.42, at - 0.14)), blow(T, at - 0.16, at)
				local dig = smooth(span(T, at + 0.05, at + 0.35))
				local jolt = Stage.Swing(T - at, 40, 12)
				local turns = h.Fold(1 - 0.12 * down - 0.1 * dig)
				turns.Palm = ANG(rad(-24 + 100 * down - 3 * dig + 2 * jolt), 0, 0)
				h.Stand(w.Space * CF(INSIDE + V(side * 44, -92 + 74 * up - 3 * down + 1.2 * jolt, -7 - 4 * dig)) * ANG(rad(4 * down), rad(-9 * side), rad(-5 * side)), turns, 1.3)
				h.Show("GripGlow", false)
				h.Light(0, 0, BURN)
			end
		end
		if shot == 3 then
			w.lit = { 0, 0, 0 }
		elseif shot == 4 then -- a crown and two eyes between them
			local u = smooth(span(T, K.brow, K.near + 1.36))
			w.boss.Only({ Body = true, Core = true, Head = true, Jaw = true })
			w.boss.Stand(w.Space * CF(INSIDE + V(0, -122 + 68 * u, -46)) * ANG(0, PI, 0), { Head = ANG(rad(-10), 0, 0) })
			w.lit = { 0.35 + 0.65 * u, 0.7, 0.8 }
			S.lamp.Parent.Position, S.lamp.Brightness = w.Space * (INSIDE + V(-14, 26, 22)), 0.8
		end
	end,
})
