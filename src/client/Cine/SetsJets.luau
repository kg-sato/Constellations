--!nocheck
-- Cine/SetsJets (2026-12-23; new on 2026-12-28 after the template, docs/WING_FILM_TEMPLATE.md; docs/SET_FILMS.md "4 Aero Jet"): "The deck". One place: a
-- round deck above the clouds in the golden evening, and on it four robot arms as high as houses, asleep with their hands on the floor. He rides up
-- through the deck on a lift, goes along a line of lamps that light up before him, and presses one large red button. The rings of lamps come on from
-- the middle to the rim, the arms stand up like the petals of a flower and bend over him. They hold out the parts of his wings and bolt them on,
-- the pack first, then one wing, then the other; one beat, and he hangs between the four open hands. The short cut begins at the button.
local Lighting = game:GetService("Lighting")
local Cine = script.Parent
local FXKit = require(Cine.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local Sets = require(Cine:WaitForChild("Sets"))
local WingStage = require(Cine:WaitForChild("WingStage"))

local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad, rgb = Vector3.new, CFrame.new, CFrame.Angles, math.rad, Color3.fromRGB
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, UP = Color3.new(1, 1, 1), Vector3.yAxis
local LAMP, OFF, CYAN, RED = rgb(255, 222, 150), rgb(74, 64, 104), rgb(96, 232, 255), rgb(255, 46, 40)
local CLOUD, STEAM, SPARKS = rgb(255, 240, 220), rgb(255, 240, 226), { WHITE, rgb(150, 240, 255), rgb(255, 210, 120) }
-- the painted sky of the golden hour; it is not in Sets.SKIES, so its faces go into the films' sky by hand
local GOLD = { Bk = "124466990131462", Dn = "109795172041738", Ft = "128011750037912", Lf = "105912992470724", Rt = "89453489092793", Up = "131175105331759" }
local EVENING = { ClockTime = 16.4, Brightness = 2.5, ExposureCompensation = 0, FogEnd = 9000, Ambient = rgb(148, 124, 128), OutdoorAmbient = rgb(192, 162, 160), AtmosphereDensity = 0.2, AtmosphereColor = rgb(255, 222, 186), AtmosphereDecay = rgb(222, 134, 118) }

WingStage.Poses({
	-- on the lift, his hands on his hips; it stops, and his knees give a little
	jetsLift = { Waist = { 6 }, Neck = { 4, 16 }, LArm = { -14, 0, -46 }, RArm = { -14, 0, 46 }, LElbow = { 86 }, RElbow = { 86 }, LLeg = { 2, 0, -10 }, RLeg = { -2, 0, 10 }, LKnee = { -4 }, RKnee = { -4 } },
	jetsStop = { RootDrop = 0.24, Waist = { -8 }, Neck = { 12 }, LArm = { 16, 0, -42 }, RArm = { 16, 0, 42 }, LElbow = { 40 }, RElbow = { 40 }, LLeg = { 36, 0, -12 }, RLeg = { 32, 0, 12 }, LKnee = { -66 }, RKnee = { -62 } },
	-- a proud march
	jetsMarchA = { Waist = { 4, 8 }, Neck = { 6, -8 }, LArm = { -34, 0, -8 }, RArm = { 52, 0, 6 }, LElbow = { 12 }, RElbow = { 20 }, LLeg = { 64, 0, -3 }, RLeg = { -14, 0, 3 }, LKnee = { -62 }, RKnee = { -6 } },
	jetsMarchB = { Waist = { 4, -8 }, Neck = { 6, 8 }, LArm = { 52, 0, -6 }, RArm = { -34, 0, 8 }, LElbow = { 20 }, RElbow = { 12 }, LLeg = { -14, 0, -3 }, RLeg = { 64, 0, 3 }, LKnee = { -6 }, RKnee = { -62 } },
	-- the flat hand on the button, all of him behind it; then a step back, chin up
	jetsPress = { RootDrop = 0.1, Root = { -16 }, Waist = { -16, 18 }, Neck = { 28, -12 }, LArm = { -30, 0, -30 }, RArm = { 74, 0, 2 }, LElbow = { 30 }, RElbow = { 4 }, LLeg = { 40, 0, -10 }, RLeg = { -14, 0, 8 }, LKnee = { -40 }, RKnee = { -18 } },
	jetsReady = { Waist = { 8 }, Neck = { 22 }, LArm = { 6, 0, -26 }, RArm = { 6, 0, 26 }, LElbow = { 30 }, RElbow = { 30 }, LLeg = { 4, 0, -9 }, RLeg = { -4, 0, 9 }, LKnee = { -8 }, RKnee = { -4 } },
	-- a part bangs onto his back: belly first, onto his toes
	jetsJolt = { Waist = { 22 }, Neck = { -8 }, LArm = { -40, 0, -50 }, RArm = { -40, 0, 50 }, LElbow = { 26 }, RElbow = { 26 }, LLeg = { -16, 0, -8 }, RLeg = { 22, 0, 8 }, LKnee = { -8 }, RKnee = { -34 } },
	jetsProud = { Waist = { 10 }, Neck = { 6 }, LArm = { 4, 0, -62 }, RArm = { 4, 0, 62 }, LElbow = { 18 }, RElbow = { 18 }, LLeg = { 0, 0, -9 }, RLeg = { 0, 0, 9 }, LKnee = { -2 }, RKnee = { -2 } },
	jetsHang = { Waist = { 12, -14 }, Neck = { 12, 10 }, LArm = { 128, 0, -18 }, RArm = { -26, 0, 58 }, LElbow = { 8 }, RElbow = { 26 }, LLeg = { -8, 0, -7 }, RLeg = { 24, 0, 8 }, LKnee = { -18 }, RKnee = { -60 } },
})

------------------------------------------------------------------------------------------------------------ the robot arms

local BIG = 1.5 -- they were made for a smaller deck
local SHOULDER, UPPER, FORE, GRASP = V(0, 5 * BIG, 0), 11 * BIG, 10 * BIG, 2.7 * BIG -- as in tools/art/wing_sets_jets.py
local PINS = { CF(-0.95 * BIG, 0, -1.55 * BIG), CF(0.95 * BIG, 0, -1.55 * BIG) } -- what the two fingers turn about
local ARMS = { V(-15, 0, -21), V(15, 0, -21), V(-25, 0, 1), V(25, 0, 1) }

-- how a machine moves: off at once, a stop, a small overshoot
local function over(u)
	u = math.clamp(u, 0, 1) - 1
	return 1 + 2 * u * u * u + u * u
end

-- two bones and a hand: where the joints are so that the grip holds the point `hold` and looks along `way`, open = degrees (set space)
local function solve(a, hold, way, open)
	local from = a.at + SHOULDER
	local d = hold - way * GRASP - from
	local far, dir = math.clamp(d.Magnitude, 5, UPPER + FORE - 0.2), if d.Magnitude > 0.1 then d.Unit else UP
	local up = UP - dir * dir.Y
	up = if up.Magnitude > 0.08 then up.Unit else (a.at * V(1, 0, 1)).Unit -- straight up: its elbow goes outward
	local c = (UPPER * UPPER + far * far - FORE * FORE) / (2 * UPPER * far)
	local elbow, wrist = from + (dir * c + up * math.sqrt(math.max(1 - c * c, 0))) * UPPER, from + dir * far
	local flat = (wrist - from) * V(1, 0, 1)
	if flat.Magnitude > 2 then
		a.yaw = flat
	end
	local grip = CFrame.lookAlong(wrist, way, if math.abs(way.Y) > 0.96 then V(0, 0, 1) else UP)
	local fore = wrist - elbow
	a.joints = { CFrame.lookAlong(a.at, a.yaw), CFrame.lookAlong(from, elbow - from, up), CFrame.lookAlong(elbow, fore, if math.abs(fore.Unit.Y) > 0.96 then -a.yaw else UP), grip,
		grip * PINS[1] * ANG(0, rad(open), 0) * PINS[1]:Inverse(), grip * PINS[2] * ANG(0, -rad(open), 0) * PINS[2]:Inverse() }
end

-- the parts they bring: when each one is locked on (0 to 1 between K.grow and K.up), which arm holds it, where on it (from the wings' root), and where it
-- comes from (set space; he faces the lens, so his right wing is at -X)
local LOTS = {
	Mount = { at = 0.24, arm = 1, hand = V(0, 0.4, 1.4), from = V(-7, 9, -9) },
	WingR = { at = 0.5, arm = 3, hand = V(4.6, 1.2, 1.6), from = V(-13, 6, -2) },
	WingL = { at = 0.76, arm = 4, hand = V(-4.6, 1.2, 1.6), from = V(13, 6, -2) },
}
-- how far a part still is from its place (set space): brought quickly, a stop to aim, and slammed in
local function away(K, lot, T)
	local t = K.grow + lot.at * (K.up - K.grow)
	return lot.from * (1 - 0.8 * over(span(T, K.grow - 0.15, t - 0.2)) - 0.2 * span(T, t - 0.09, t) ^ 2), T >= t
end

------------------------------------------------------------------------------------------------------------ the place, in set space

local DECK, LIFT = 3.2, V(0, 0.95, 29) -- how much larger the turntable is than it was made; where the lift stops
local BUTTON, RISE = V(1.9, 0, -4.3), 2.6 -- the button's foot, how high it is

local function part(w, shape, size, cf, color, neon)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Shape, p.Material, p.Color, p.Size = shape, if neon then Enum.Material.Neon else Enum.Material.SmoothPlastic, color, size
	p.CFrame, p.Parent = w.Space * cf, w.Folder
	return p
end
local function disc(w, r, y0, y1, at, color, neon) -- a round slab from y0 to y1
	return part(w, Enum.PartType.Cylinder, V(y1 - y0, 2 * r, 2 * r), CF(at.X, (y0 + y1) / 2, at.Z) * ANG(0, 0, rad(90)), color, neon)
end

local function build(w)
	local S = { rings = {}, line = {}, arms = {}, limbs = {}, limbParts = {}, places = {}, eyes = {} }
	task.spawn(function() -- the sky's pictures, before the film needs them
		local list = {}
		for _, id in GOLD do
			table.insert(list, "rbxassetid://" .. id)
		end
		FXKit.load(list)
	end)
	local deck = w.Prop("JetsTable", ANG(0, math.pi, 0), DECK)
	for i = 1, 3 do
		S.rings[i] = Sets.Parts(deck, "Glow" .. i)
	end
	S.lift, S.shaft = w.Prop("JetsTable", CF(), 0.36), disc(w, 5.5, 0.03, 0.66, LIFT, rgb(26, 26, 50))
	S.liftGlow = Sets.Parts(S.lift, "Glow")
	for i, z in { 26, 22.5, 19, 10.5, 7, 3.5 } do -- the line of lamps from the lift to the button; between the third and the fourth lies the inner ring
		S.line[i] = {}
		for side = -1, 1, 2 do
			table.insert(S.line[i], part(w, Enum.PartType.Block, V(1.3, 0.5, 1.3), CF(side * 6, 0.45, z), OFF, true))
		end
	end
	disc(w, 2.3, -0.2, 0.5, BUTTON, rgb(52, 62, 124))
	disc(w, 1.75, 0.45, RISE - 0.75, BUTTON, rgb(250, 246, 242))
	disc(w, 2, RISE - 0.8, RISE - 0.35, BUTTON, rgb(250, 132, 32))
	S.cap = { disc(w, 1.55, RISE - 0.4, RISE + 0.25, BUTTON, RED), disc(w, 1.25, RISE + 0.2, RISE + 0.5, BUTTON, RED) }
	S.capAt = { S.cap[1].CFrame, S.cap[2].CFrame }
	for i, at in ARMS do
		local a = { at = at, yaw = V(-at.X, 0, 4 - at.Z), side = math.sign(at.X) }
		for k, name in { "JetsArmBase", "JetsArmUpper", "JetsArmFore", "JetsArmGrip" } do
			local m = w.Prop(name, CF(at), BIG)
			for _, p in Sets.Parts(m) do
				table.insert(S.limbs, { arm = a, rel = (w.Space * CF(at)):ToObjectSpace(p.CFrame), kind = if p.Name:find("FingerL") then 5 elseif p.Name:find("FingerR") then 6 else k })
				table.insert(S.limbParts, p)
			end
			if k == 4 then
				table.move(Sets.Parts(m, "GlowEye"), 1, 1, i, S.eyes)
			end
		end
		S.arms[i] = a
	end
	w.Sea(-40, 6.8, CLOUD, 1, Vector3.zero, 1)
	w.Sea(-26, 2, CLOUD, 1, Vector3.zero, 1)
	for i, c in { { "Bank", -150, -16, -150, 0.9 }, { "Bank", 170, -18, -170, 1 }, { "Bank", -120, -18, 180, 0.9 }, { "Wad1", -58, -14, -30, 3.4 }, { "Wad2", 60, -14, -22, 3.2 }, { "Wad1", 40, -14, -58, 3.4 }, { "Wad2", -34, -14, -62, 3 }, { "Wad1", 62, -14, 40, 3.6 }, { "Wad2", -64, -14, 36, 3.4 } } do
		w.Cloud(c[1], CF(c[2], c[3], c[4]) * ANG(0, i * 1.9, 0), c[5], CLOUD)
	end
	-- the two lights that run round the rim
	S.runs = {}
	for i = 1, 2 do
		local p = part(w, Enum.PartType.Block, V(1.8, 0.9, 1.8), CF(), CYAN, true)
		local t = Instance.new("Trail")
		for k, y in { 0.9, -0.3 } do
			local a = Instance.new("Attachment")
			a.Position, a.Parent = V(0, y, 0), p
			t["Attachment" .. (k - 1)] = a
		end
		t.Texture, t.FaceCamera, t.LightEmission, t.LightInfluence = TX.beamSoft or "", true, 0.4, 0
		t.Color, t.Lifetime, t.Transparency = ColorSequence.new(WHITE, CYAN), 0.4, NumberSequence.new(0.1, 1)
		t.Parent = p
		S.runs[i] = { p = p, t = t }
	end
	S.fill = w.Light(30)
	S.fill.Color = rgb(255, 226, 196)
	return S
end

return WingStage.New({
	Slot = "Jets", Tier = 4, Build = build,
	Sky = 1, Light = EVENING, Haze = rgb(255, 226, 206), Cloud = rgb(255, 214, 178), Grade = { Saturation = -0.12, Brightness = 0.04, Contrast = -0.04, In = 0.05 }, -- the game's own grading makes the painted gold mustard
	Bed = "BedHangar", Cue = "CueJets", Dust = STEAM,
	Sound = { land = "HitMetal", grab = "CountBeep", answer = "RobotArm", grow = false },
	Pose = { arrive = "jetsLift", land = "jetsStop", walkA = "jetsMarchA", walkB = "jetsMarchB", reach = "jetsPress", mine = "jetsReady", grow = "jetsReady", hang = "jetsHang" },
	Walk = { LIFT, V(0, 0.15, 3) }, WalkStep = 0.24, Touch = CF(0, 0, -1.4), Floor = V(0, 0.2, 6), Hang = V(0, 18, 2), Leap = 10,
	Grow = { From = {}, Colors = SPARKS, Tint = WHITE },

	Arrive = function(u) -- the lift turns as it rises
		return CF(LIFT - UP * (11 * (1 - u) ^ 1.15)) * ANG(0, 1.2 * (1 - smooth(u)), 0)
	end,

	Shots = function(w)
		return {
			arrive = { Cam = { V(10, 2.6, 6), V(7.5, 3.6, 13) }, Look = { V(0, 3.6, 29), V(0, 4.4, 29) }, Mm = { 22, 29 }, Hand = 0.1 },
			cross = { Cam = { V(9, 10, 56), V(6.5, 8, 47) }, Look = { V(-0.5, 13, -12), V(-0.5, 12, -12) }, Mm = { 20, 21 }, Hand = 0.05 }, -- the four sleeping arms, and he is small between them
			touch = { Cam = { V(-4.8, 6.4, -13), V(-4, 5.8, -11.8) }, Look = { V(0.6, 3.4, -2.4), V(0.5, 3.6, -2) }, Mm = { 21, 24 }, Hand = 0.05 },
			answer = { Cam = { V(-11, 2.8, 34), V(-7, 4, 43) }, Look = { V(0, 19, -8), V(0, 17.5, -8) }, Mm = { 19, 20 }, Hand = 0.12 },
			grow = { Cam = { V(-6, 2.8, 21), V(-1.6, 3.8, 25) }, Look = { V(0, 5.6, 6), V(0, 7, 6) }, Mm = { 25, 20 }, Hand = 0.05 },
			hero = { Cam = { V(-8, 5.5, 25), V(-8.8, 11.5, 28) }, Look = WingStage.Beat(w, V(-3.4, 7, 4), V(-5.6, 20.6, -1)), Mm = { 24, 26 }, Hand = 0.05, Ease = "Out" },
		}
	end,

	Cues = function(w, K, cue, sound, pose)
		local FX = w.FX
		cue(0, { Do = function() -- the low sun stands behind the arms
			local sky = Lighting:FindFirstChild("FilmSky")
			for face, id in if sky then GOLD else {} do
				sky["Skybox" .. face] = "rbxassetid://" .. id
				sky.SkyboxOrientation = V(0, 180, 0)
			end
		end })
		if not w.Short then
			sound(0.35, "RobotArm", { Pitch = 0.7, Volume = 0.6 })
		end
		cue(K.grab, { Sfx = "ClampLock", Opts = { Volume = 0.5, Pitch = 1.3 }, Do = function()
			FX.Burst("JetsPress", function()
				return FXKit.layers(R.twinkles(8), Sets.Core(3, 1))
			end, CF(w.P(BUTTON.X, RISE + 0.4, BUTTON.Z)), RED, 1)
		end })
		sound(K.answer + 0.62, "RobotArm", { Pitch = 1.15, Volume = 0.7 })
		sound(K.answer, "TurbineSpool", { Land = K.up - K.answer, Volume = 0.6 })
		local n = 0
		for _, name in { "Mount", "WingR", "WingL" } do
			local lot = LOTS[name]
			local t = K.grow + lot.at * (K.up - K.grow)
			n += 1
			cue(t, { Sfx = "ClampLock", Opts = { Pitch = 0.94 + 0.06 * n }, Shake = { 0.3 + 0.1 * n, 0.2 }, Do = function()
				local at = CF(w.Me.Torso.CFrame * w.new.Attach * (lot.hand * V(0.4, 1, 0.6)))
				FX.Burst("JetsClank", function()
					return FXKit.layers(R.twinkles(6), Sets.Core(3.4, 1))
				end, at, CYAN, 1)
				FX.Chunks({ At = at.Position, N = 10, R = 0.8, Speed = 26, Size = { 0.12, 0.34 }, Life = 0.7, G = 70, Colors = SPARKS, Glow = true })
			end })
			pose(t - 0.02, "jetsJolt", 0.06)
			if n < 3 then -- after the last one he crouches for the beat
				pose(t + 0.16, "jetsProud", 0.14)
			end
		end
	end,

	Step = function(w, T, K)
		local S, me = w.Set, w.Me
		me.Look = if T >= K.cross and T < K.touch then w.P(16 * math.sin((T - K.cross) * 3.6), 15, -16) elseif T >= K.touch and T < K.grab then w.P(BUTTON.X, RISE, BUTTON.Z) elseif T >= K.answer + 0.7 and T < K.grow then w.P(0, 16, 14) else nil
		-- the lift, and the dark hole it comes out of
		local y = if T < K.land then me.Feet.Position.Y - w.Space.Y else LIFT.Y
		S.lift:PivotTo(w.Space * CF(LIFT.X, y, LIFT.Z) * (if T < K.land then me.Feet.Rotation else CFrame.identity))
		S.shaft.Transparency = if T < K.land then 0 else 1
		Sets.Paint(S.liftGlow, LAMP)
		-- the button goes down with his hand and stays there
		local down = 0.42 * smooth((T - K.grab + 0.05) / 0.08)
		for i, p in S.cap do
			p.CFrame = S.capAt[i] - UP * down
			p.Material = if down > 0.2 then Enum.Material.Neon else Enum.Material.SmoothPlastic
		end
		-- the lamps: a pair just ahead of each of his steps; the rings from the middle to the rim, and a light round it both ways
		for i, l in S.line do
			Sets.Paint(l, OFF:Lerp(LAMP, smooth((T - K.cross - 0.2 * (i - 1)) / 0.12)):Lerp(CYAN, smooth((T - K.grab - 0.1) / 0.2)))
		end
		for i, r in S.rings do
			Sets.Paint(r, OFF:Lerp(LAMP, smooth((T - K.answer - 0.16 * (i - 1)) / 0.2)))
		end
		local u = (T - K.answer) / 0.9
		for i, r in S.runs do
			local a = math.pi * math.clamp(u, 0, 1) * (if i == 1 then 1 else -1)
			r.p.CFrame = w.Space * ANG(0, a, 0) * CF(0, 0.6, 46.4)
			r.p.Transparency, r.t.Enabled = if u > 0 and u < 1 then 0 else 1, u > 0 and u < 1 and not w.Calm
		end
		for i, e in S.eyes do
			e.Color = OFF:Lerp(CYAN, smooth((T - K.grab - 0.15 - 0.05 * i) / 0.1))
		end
		S.fill.Parent.Position = me.Torso.Position + V(-5, 4, 11)
		S.fill.Brightness = 0.7
	end,

	Late = function(w, T, K)
		local S, me = w.Set, w.Me
		local growing = T >= K.grow and T < K.up
		local root = w.Space:ToObjectSpace(me.Torso.CFrame * w.new.Attach)
		if growing then -- the parts of his wings are there from the first second, in the arms' hands
			local shift = {}
			for name, lot in LOTS do
				shift[name] = away(K, lot, T)
			end
			local g = w.new
			for i, e in g.all do
				e.p.Transparency, e.p.Color = e.trans or 0, e.color
				g.cfs[i] += w.Space:VectorToWorldSpace(shift[(e.p.Name:gsub("Glow.*", ""))] or shift.Mount)
			end
			workspace:BulkMoveTo(g.list, g.cfs, Enum.BulkMoveMode.FireCFrameChanged)
		end
		for i, a in S.arms do
			-- asleep, its hand on the floor; it stands up; it bends over him; it brings its part; it opens out behind him like a petal
			local out = (a.at * V(1, 0, 1)).Unit
			local keys = { { -99, 0.01, a.at - out * 9 + UP * 2.4, -UP - out * 0.25, 0 }, { K.answer + 0.05 * i, 0.5, a.at + out * 3 + UP * 33, UP + out * 0.2, 36 },
				{ K.answer + 0.62 + 0.03 * i, 0.4, V(a.at.X * 0.42, 17 + (i % 2), a.at.Z * 0.3 + 5), V(-a.at.X * 0.5, -10, 4), 20 } }
			for name, lot in LOTS do
				if lot.arm == i then
					local shift, on = away(K, lot, T)
					table.insert(keys, { K.grow - 0.16, 0.01, root * lot.hand + shift, V(-a.side * 0.5, -0.35, 0.8), 4 })
					if on then
						table.insert(keys, { K.grow + lot.at * (K.up - K.grow), 0.3, a.at * 0.8 + UP * 24, V(-a.side * 0.3, -0.7, 0.6), 34 })
					end
				end
			end
			table.insert(keys, { K.up - 0.05, 0.55, a.at * 1.15 + out * 5 + UP * 36, UP + out * 0.5, 40 })
			local n = 1
			while keys[n + 1] and T >= keys[n + 1][1] do
				n += 1
			end
			local k, b = keys[n], keys[n - 1] or keys[n]
			local e = over((T - k[1]) / k[2])
			solve(a, b[3]:Lerp(k[3], e), b[4].Unit:Lerp(k[4].Unit, e).Unit, b[5] + (k[5] - b[5]) * e)
		end
		for i, l in S.limbs do
			S.places[i] = w.Space * l.arm.joints[l.kind] * l.rel
		end
		workspace:BulkMoveTo(S.limbParts, S.places, Enum.BulkMoveMode.FireCFrameChanged)
	end,
})
