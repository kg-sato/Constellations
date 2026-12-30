--!nocheck
-- Cine/SetsRainbow (2026-12-23; new on 2026-12-28 after the template, docs/WING_FILM_TEMPLATE.md; docs/SET_FILMS.md "2 Rainbow"): "The lake". One
-- place after the rain, all of it slate: a round lake between waterfalls, and in it an arch as high as a tower that has lost its colours. He shoots off
-- the end of a slide onto a stone, hops from stone to stone, and touches the only thing that is still bright, a drop that hangs in the air. It
-- flies to both feet of the arch, seven colours climb it one after the other, the valley gets its own back and the sun comes. The seven bands run
-- onto his back and become his wings; one beat, and he hangs in the middle of the arch. The short cut begins at the drop.
local Cine = script.Parent
local FXKit = require(Cine.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local Shine = require(Cine.Parent:WaitForChild("Flight"):WaitForChild("Shine"))
local Sets = require(Cine:WaitForChild("Sets"))
local WingStage = require(Cine:WaitForChild("WingStage"))

local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad, rgb = Vector3.new, CFrame.new, CFrame.Angles, math.rad, Color3.fromRGB
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, UP = Color3.new(1, 1, 1), Vector3.yAxis

local HUES = { rgb(255, 72, 104), rgb(255, 140, 56), rgb(255, 212, 62), rgb(92, 216, 108), rgb(46, 194, 240), rgb(92, 130, 255), rgb(170, 104, 255) }
local SLATE, PEARL, LEAD = rgb(150, 156, 178), rgb(186, 194, 218), rgb(104, 116, 144)
local AIR = Sets.Section(2) -- the light of Rainbow Cloudlands; before the arch wakes less of it, and grey
local AFTER_RAIN = Sets.Section(2, { Brightness = 1.7, Ambient = rgb(112, 114, 134), OutdoorAmbient = rgb(140, 144, 166), AtmosphereColor = rgb(190, 196, 216), AtmosphereDecay = rgb(130, 138, 166) }).Light
local GRADE = { Tint = AIR.Grade.Tint, Brightness = AIR.Grade.Brightness, Contrast = 0.08, Saturation = -0.5, In = 0.05 } -- X.Step gives it its colour back with the valley's

WingStage.Poses({
	-- down the slide on his seat, both arms up; off its end he rows with everything he has
	rainbowSlide = { RootDrop = 1, Root = { 16 }, Waist = { -6 }, Neck = { 6 }, LArm = { 164, 0, -28 }, RArm = { 164, 0, 28 }, LElbow = { 14 }, RElbow = { 14 }, LLeg = { 96, 0, -10 }, RLeg = { 104, 0, 10 }, LKnee = { -16 }, RKnee = { -28 } },
	rainbowRow = { Waist = { -10, 12 }, Neck = { 8 }, LArm = { 110, 0, -70 }, RArm = { -30, 0, 84 }, LElbow = { 18 }, RElbow = { 24 }, LLeg = { 70, 0, -20 }, RLeg = { 20, 0, 24 }, LKnee = { -60 }, RKnee = { -70 } },
	-- one foot down first, the arms wide: the stone is wet
	rainbowTip = { RootDrop = 0.34, Root = { -4, 0, 8 }, Waist = { -8, 0, -10 }, Neck = { 12, 0, 6 }, LArm = { 10, 0, -84 }, RArm = { 24, 0, 112 }, LElbow = { 14 }, RElbow = { 16 }, LLeg = { 58, 0, -16 }, RLeg = { 40, 0, 12 }, LKnee = { -88 }, RKnee = { -72 } },
	rainbowHopA = { Waist = { -4 }, Neck = { 10 }, LArm = { 60, 0, -66 }, RArm = { 60, 0, 66 }, LElbow = { 20 }, RElbow = { 20 }, LLeg = { 66, 0, -4 }, RLeg = { 30, 0, 4 }, LKnee = { -70 }, RKnee = { -84 } },
	rainbowHopB = { RootDrop = 0.3, Root = { -8 }, Waist = { -14 }, Neck = { 22 }, LArm = { -34, 0, -40 }, RArm = { -34, 0, 40 }, LElbow = { 16 }, RElbow = { 16 }, LLeg = { 56, 0, -8 }, RLeg = { 48, 0, 8 }, LKnee = { -86 }, RKnee = { -80 } },
	-- one finger to the drop, on the tips of his toes; then both hands away from it
	rainbowPoke = { Root = { -8 }, Waist = { -10, 20 }, Neck = { 18, -12, 6 }, LArm = { -20, 0, -36 }, RArm = { 104, 0, 2 }, LElbow = { 44 }, RElbow = { 6 }, LLeg = { 6, 0, -5 }, RLeg = { -22, 0, 6 }, LKnee = { -8 }, RKnee = { -26 } },
	rainbowWonder = { Waist = { 12 }, Neck = { 20 }, LArm = { 74, 0, -66 }, RArm = { 74, 0, 66 }, LElbow = { 48 }, RElbow = { 48 }, LLeg = { 12, 0, -8 }, RLeg = { -8, 0, 8 }, LKnee = { -16 }, RKnee = { -8 } },
	rainbowHang = { Waist = { 18, -8 }, Neck = { 12, 8 }, LArm = { 10, 0, -124 }, RArm = { 10, 0, 124 }, LElbow = { 10 }, RElbow = { 10 }, LLeg = { -12, 0, -9 }, RLeg = { 34, 0, 8 }, LKnee = { -26 }, RKnee = { -74 } },
})

------------------------------------------------------------------------------------------------------------ the place, in set space

local ARCH, FOOT, TOP = V(0, 0, -38), 68, 84 -- its middle stands on the water; how far out its feet are, how high it is
-- the stepping stones, from where he lands to the great one in the middle (RainbowStones, turned so that they lead away from the lens)
local TURN = rad(240.2)
local STONES = { V(8, 0.9, 48.4), V(7.5, 0.9, 33.1), V(4.8, 0.9, 17.7), V(0, 1.2, 4) }
local DROP = V(1.55, 5.7, -3.45)
-- the slide: its end hangs behind the first stone, and he comes down to it from the hills; the ride's points stand in the model
local GO = V(-0.25, 0, -0.97).Unit
local SLIDE = CF(15.5, 36, 77.5) * CFrame.lookAlong(Vector3.zero, GO) * CFrame.lookAlong(Vector3.zero, V(-0.406, 0, 0.914)):Inverse() * CF(-35, -38, 66)
local RIDE = Sets.Curve((function()
	local p = {}
	for i, q in { V(140, 38, -232), V(94, 18, -170), V(64, 13, -126), V(47, 21, -93), V(35, 38, -66) } do
		p[i] = SLIDE * q
	end
	return p
end)())
local WALLS = { { -60, 178, 0.75 }, { 63, 180, 0.75 }, { -17, 330, 0.8 }, { 127, 188, 0.75 }, { -148, 188, 0.75 } } -- section 2's own: degrees round the lake (0 = behind the arch), how far, scale
local FALLS = { { -66, 48, -138, 165, 0.52 }, { 86, 38, -160, 200, 0.42 } } -- x, y, z, turn, scale
local TREES = { { -112, -78, 1.5, 6 }, { -122, -20, 1.8, 2 }, { -40, -128, 1.3, 1 }, { 24, -130, 1.2, 3 }, { 118, -34, 1.6, 1 }, { 104, -96, 1.6, 3 }, { -112, 62, 1.6, 7 }, { 116, 50, 1.6, 3 }, { -58, 126, 1.5, 1 }, { 76, 122, 1.4, 5 } } -- lollipops: x, z, scale, colour

-- each ribbon runs into its own part of the pair: right and up on his back, in studs of the grown pair; and how it swings on its way (sideways, up)
local INTO = { V(2.7, -1.5, 0.7), V(4.4, 0.6, 0.7), V(2.6, 2.2, 0.7), V(0, 0.5, 0.9), V(-2.6, 2.2, 0.7), V(-4.4, 0.6, 0.7), V(-2.7, -1.5, 0.7) }
local SWING = { V(4, 19, 4), V(9, 15, 4), V(5, 7, 4), V(1.5, 0, 4), V(-5, 7, 4), V(-9, 15, 4), V(-4, 19, 4) }
local THICK = { 3.8, 2.5, 1.7 } -- glow, core, strands
local ENDS = {} -- how clear each of a ribbon's six beams is along its way: only the outermost bit of both ends fades out
for j, clear in { 0.3, 0, 0.1, 0.3, 0, 0.1 } do
	ENDS[j] = FXKit.seqT(if j < 4 then { 0, 1, 0.25, clear, 1, clear } else { 0, clear, 0.88, clear, 1, 0.8 })
end
local function hue(x) -- 0 to 7 round the rainbow
	x %= 7
	return HUES[1 + math.floor(x)]:Lerp(HUES[1 + (math.floor(x) + 1) % 7], x % 1)
end

local function build(w)
	local S = { bands = {}, land = {}, blooms = {} }
	-- what has lost its colour: its parts, how long after the arch it gets it back, what it was and what it will be
	local function grey(parts, z, x, from, to)
		if #parts > 0 then
			table.insert(S.land, { parts = parts, late = 0.3 + (V(x, 0, z) - ARCH).Magnitude / 420, from = from, to = to })
		end
	end
	local arch = w.Prop("RainbowBands", CF(ARCH))
	for k = 1, 7 do
		S.bands[k] = {}
		for j = 1, 5 do
			S.bands[k][j] = Sets.Parts(arch, "TintB" .. k .. "S" .. j)
		end
	end
	local slide = w.Prop("RainbowSlide", SLIDE)
	for k = 1, 7 do
		grey(Sets.Parts(slide, "TintB" .. k), 90 + 10 * k, 0, PEARL, HUES[k])
	end
	-- what is painted (all that is no Tint) only grows dark: its colours are in it
	local function dull(m, z, x)
		local parts = {}
		for _, p in Sets.Parts(m) do
			if not p.Name:find("_Tint", 1, true) then
				table.insert(parts, p)
			end
		end
		grey(parts, z, x, SLATE, WHITE)
	end
	w.Prop("RainbowStones", ANG(0, TURN, 0))
	dull(w.Prop("RainbowPool", ANG(0, TURN, 0)), 40, 0)
	dull(w.Prop("RainbowGround", CF()), -110, 0)
	for _, q in WALLS do
		local a, y = rad(q[1]), 132 * q[3] - 6
		local at = V(math.sin(a) * q[2], y, -math.cos(a) * q[2])
		local cf = CFrame.lookAt(at, V(0, y, 0))
		dull(w.Prop("CumulusWall", cf, q[3]), at.Z, at.X)
		local g = S.land[#S.land]
		g.ash = w.Prop("RainbowAsh", cf, q[3]) -- it has rainbows of its own: until the great one wakes its grey copy stands there
		Sets.Paint(Sets.Parts(g.ash), SLATE)
	end
	for _, q in FALLS do
		local m = w.Prop("RainbowGate", CF(q[1], q[2], q[3]) * ANG(0, rad(q[4]), 0), q[5])
		dull(m, q[3], q[1])
		grey(Sets.Parts(m, "TintWater"), q[3], q[1], PEARL, HUES[5]:Lerp(WHITE, 0.2))
	end
	for _, q in TREES do
		local y = if q[2] < -127 then 5 else 2.5
		local m = w.Prop("RainbowTree", CFrame.lookAt(V(q[1], y, q[2]), V(0, y, 0)), q[3])
		dull(m, q[2], q[1])
		grey(Sets.Parts(m, "TintCrown"), q[2], q[1], SLATE, HUES[q[4]])
	end
	for i = 1, 11 do -- flowers on the shore behind the arch: they spring up when their colour is there
		local a = rad(105 + 150 * i / 11)
		local m, c = w.Prop("RainbowBloom", CF()), HUES[1 + (i * 3) % 7]
		Sets.Paint(Sets.Parts(m, "TintHead"), c:Lerp(WHITE, 0.25))
		m.Parent = nil
		S.blooms[i] = { m = m, at = w.Space * CF(112 * math.sin(a), 2.4, 112 * math.cos(a)) * ANG(0, i * 2, 0), k = 1.5 + 0.25 * (i % 3), late = 0.55 + 0.04 * i, s = 0 }
	end
	-- the water: a little see-through, so that what lies upside down under it is its faint mirror image
	S.pond = Instance.new("Part")
	S.pond.Anchored, S.pond.CanCollide, S.pond.CanQuery, S.pond.CanTouch, S.pond.CastShadow = true, false, false, false, false
	S.pond.Shape, S.pond.Material, S.pond.Transparency, S.pond.Reflectance = Enum.PartType.Cylinder, Enum.Material.SmoothPlastic, 0.2, 0.05
	S.pond.Size, S.pond.CFrame, S.pond.Parent = V(0.4, 208, 208), w.Space * CF(0, -0.2, 0) * ANG(0, 0, rad(90)), w.Folder
	grey({ S.pond }, -20, 0, LEAD, rgb(44, 178, 236))
	-- the drop: clear like a sweet, all colours run up through it, a light inside and a glow round it
	S.drop, S.dropBands = w.Prop("RainbowDrop", CF(DROP)), {}
	S.dropCore = Sets.Parts(S.drop, "GlowCore")[1]
	for _, p in Sets.Parts(S.drop, "TintB") do
		p.Transparency, p.Reflectance = 0.1, 0.04
		S.dropBands[tonumber(p.Name:match("%d+$"))] = p
	end
	local spot = Sets.Parts(S.drop, "GlowShine")[1]
	spot.Transparency, spot.Color = 0.25, rgb(176, 182, 206)
	S.dropGlow = Shine.Halo(S.dropCore, { Size = 7, Alpha = 0.5 })
	S.glints = w.Emitter(CF(DROP + UP * 0.3), V(3, 4, 3), { tex = TX.twinkle, book = "loop", rate = 9, life = NumberRange.new(0.6, 1), size = FXKit.seq({ 0, 0.9, 0 }, 0.3), alpha = FXKit.fade(0, 0.1, 0.7), speed = NumberRange.new(0.2, 1), accel = V(0, 1.5, 0) })
	S.shine = w.Light(16)
	S.sun = w.Emitter(CF(), V(1, 1, 1), { tex = TX.glow, rate = 12, life = NumberRange.new(0.5), size = NumberSequence.new(300), alpha = FXKit.fade(0.35, 0.3, 0.3), color = ColorSequence.new(rgb(255, 226, 150)), light = 0.9, speed = NumberRange.new(0), locked = true })
	S.ribbons = {}
	local heads = w.Light(0).Parent -- a spark runs ahead of every ribbon and stays where it goes into the wing
	heads.CFrame = w.Space
	for i, c in HUES do
		local box, at = Instance.new("Folder"), Instance.new("Attachment")
		box.Name, box.Parent, at.Parent = "Ribbon", w.Folder, heads
		local q = { r = Shine.Ribbon(box, { w.P(0, 40, -34), w.P(0, 20, -20), w.P(0, 4, 0) }, { Color = Sets.Vivid(c, 0.95, 1), Speed = 1.6 }), at = at, beams = {} }
		for _, b in box:GetDescendants() do
			if b:IsA("Beam") then
				table.insert(q.beams, b)
				b.LightEmission = if #q.beams % 3 == 0 then 0.7 else 0 -- before a bright sky pure light would lose its colour: only the strands in it shine
			end
		end
		q.halo = Shine.Halo(at, { Color = c:Lerp(WHITE, 0.3), Size = 3.4, Alpha = 0.8, Star = true })
		q.r.Show(0)
		q.halo.Show(0)
		S.ribbons[i] = q
	end
	return S
end

return WingStage.New({
	Slot = "Rainbow", Tier = 2, Build = build,
	SkyTurn = 90, Light = AFTER_RAIN, Haze = AIR.Haze, Cloud = rgb(226, 214, 246), Grade = GRADE, -- turned: the rainbow that is painted into this sky stands at the side, out of the picture
	Bed = "BedSky", Cue = "CueRainbow", Dust = rgb(236, 250, 255),
	Sound = { land = false, grab = "RingChime", answer = false },
	Pose = { arrive = "rainbowSlide", land = "rainbowTip", walkA = "rainbowHopA", walkB = "rainbowHopB", reach = "rainbowPoke", mine = "rainbowWonder", hang = "rainbowHang" },
	Walk = { STONES[1], STONES[4] }, WalkStep = 0.3, Touch = CF(0, 1.2, 1.2), Floor = V(0, 1.2, 0), Hang = V(0, 14, -4), Leap = 8,
	Grow = { From = { V(-52, 30, -36), V(52, 30, -36), V(-24, 58, -36), V(24, 58, -36) }, Colors = HUES, Tint = WHITE, Swell = function(u)
		return 0.15 + 0.85 * smooth(u / 0.85)
	end },

	Arrive = function(u)
		if u < 0.62 then
			local p, d = RIDE(0.45 + 0.55 * u / 0.62)
			return CFrame.lookAlong(p + UP * 0.3, V(d.X, d.Y * 0.5, d.Z))
		end
		local v = (u - 0.62) / 0.38
		return CFrame.lookAlong(RIDE(1):Lerp(STONES[1], v) + UP * (24 * v * (1 - v)), GO:Lerp(-Vector3.zAxis, v))
	end,

	Shots = function(w, _, chest)
		return {
			arrive = { Cam = { V(-3, 2.6, 23), V(-1, 3.4, 29) }, Look = chest, Mm = { 21, 28 }, Hand = 0.2 },
			cross = { Cam = { V(15, 12, 76), V(12, 9.5, 60) }, Look = { V(1, 24, -38), V(1, 22, -38) }, Mm = { 19, 20 }, Hand = 0.1 }, -- the whole arch, and he is small before it
			touch = { Cam = { V(-4.6, 6.8, -10.6), V(-3.6, 6.2, -9.2) }, Look = { V(0.5, 4.4, -0.4), V(0.4, 4.6, 0.2) }, Mm = { 21, 24 }, Hand = 0.12 },
			answer = { Cam = { V(-14, 3.4, 30), V(-10, 4.4, 38) }, Look = { V(0, 30, -38), V(0, 27, -38) }, Mm = { 19, 20 }, Hand = 0.2 },
			grow = { Cam = { V(-6, 3.8, 15), V(-1.6, 4.8, 19) }, Look = { V(0, 6.6, 0), V(0, 8, 0) }, Mm = { 25, 20 }, Hand = 0.12 },
			hero = { Cam = { V(-8, 5, 19), V(-8.8, 8, 22) }, Look = WingStage.Beat(w, V(-4, 6.4, -2), V(-5.6, 16.6, -7)), Mm = { 24, 26 }, Hand = 0.1, Ease = "Out" },
		}
	end,

	Cues = function(w, K, cue, sound, pose)
		local FX = w.FX
		local function splash(at, size)
			return function()
				FX.Dust({ At = w.P(at.X, 0.3, at.Z), N = 9, R = 3.4, Out = 9, Dir = UP, Spread = 0.8, S0 = 1.1 * size, S1 = 3 * size, Life = 0.6, Color = rgb(236, 250, 255), Alpha = 0.4, Rise = -16 })
				FX.Ring({ At = w.P(at.X, 0.1, at.Z), R0 = 3, R1 = 18 * size, Sec = 0.8, H = 1.1, Color = PEARL })
			end
		end
		if not w.Short then
			sound(0, "SurfRide", { For = 0.6 })
			pose(0.6, "rainbowRow", 0.1)
			cue(K.land, { Sfx = "WaterSplash", Opts = { Volume = 0.6 }, Do = splash(STONES[1], 1.3) })
		end
		for i = 2, 4 do -- a hop, a note
			cue(K.cross + 0.6 * (i - 1) - 0.18, { Sfx = "HarpNote", Opts = { Volume = 0.35, Pitch = 0.84 + 0.14 * i }, Do = splash(STONES[i], 0.6) })
		end
		cue(K.grab, { Do = function()
			FX.Burst("RainbowDrop", function()
				return FXKit.layers(R.twinkles(12), Sets.Core(3, 0.4))
			end, CF(w.P(DROP.X, DROP.Y, DROP.Z)), WHITE, 1)
		end })
		for side = -1, 1, 2 do -- the drop flies apart, to both feet of the arch
			cue(K.answer - 0.1, { Do = function()
				FX.Stream({ From = function()
					return w.P(DROP.X, DROP.Y, DROP.Z)
				end, To = function()
					return w.P(side * FOOT, 1, ARCH.Z + 4)
				end, N = 20, Sec = 0.36, Over = 0.16, Arc = 9, Size = { 0.6, 1.5 }, Colors = HUES })
			end })
		end
		for k = 1, 7 do -- each band has its note
			sound(K.answer + 0.18 + 0.085 * (k - 1), "HarpNote", { Volume = 0.34, Pitch = ({ 1, 1.12, 1.26, 1.33, 1.5, 1.68, 1.89 })[k] })
		end
		cue(K.answer + 0.15, { Keep = true, Do = function()
			Sets.Look({ Light = AIR.Light }, 1)
		end })
	end,

	Step = function(w, T, K)
		local S, me = w.Set, w.Me
		if T >= K.cross and T < K.touch then -- three hops of 0.6 s, each with a moment on its stone
			local n = math.clamp((T - K.cross) / 0.6, 0, 2.999)
			local i = math.floor(n) + 1
			local a, b, v = STONES[i], STONES[i + 1], math.min((n - i + 1) / 0.7, 1)
			me.Feet = w.Space * CFrame.lookAlong(a:Lerp(b, v) + UP * (17 * v * (1 - v)), V(b.X - a.X, 0, b.Z - a.Z))
		end
		me.Look = if T >= K.touch and T < K.answer - 0.12 then w.P(DROP.X, DROP.Y + 0.4, DROP.Z) elseif T >= K.cross and T < K.touch then w.P(0, TOP * 0.6, ARCH.Z) else nil

		local back = T - K.answer
		for k, band in S.bands do
			for j, parts in band do
				Sets.Paint(parts, PEARL:Lerp(HUES[k], smooth((back - 0.18 - 0.085 * (k - 1) - 0.05 * (j - 1)) / 0.18)))
			end
		end
		for _, g in S.land do
			local u = smooth((back - g.late) / 0.5)
			if u ~= g.u then
				g.u = u
				Sets.Paint(g.parts, g.from:Lerp(g.to, u))
				if g.ash then
					g.ash.Parent = if u > 0 then nil else w.Folder
					for _, p in g.parts do
						p.Transparency = if u > 0 then 0 else 1
					end
				end
			end
		end
		for _, b in S.blooms do
			local t = math.clamp((back - b.late) / 0.45, 0, 1)
			local s = if t <= 0 then 0 else math.max(0.05, 1 + 1.3 * (t - 1) ^ 3 + 0.3 * (t - 1) ^ 2) -- a little too far, then back
			if s ~= b.s then
				b.s, b.m.Parent = s, if s > 0 then w.Folder else nil
				if s > 0 then
					b.m:ScaleTo(b.k * s)
					b.m:PivotTo(b.at)
				end
			end
		end
		GRADE.Saturation = -0.5 + 0.6 * smooth(back / 0.9)

		-- the drop: it hangs and all its colours run up through it; touched it swells, and flies apart as the picture opens wide
		local left = 1 - smooth((back + 0.12) / 0.1)
		local grab = smooth((T - K.grab) / 0.12)
		local now = hue(3 - T * 2.4)
		S.drop.Parent = if left > 0 then w.Folder else nil
		if left > 0 then
			S.drop:ScaleTo(0.8 * math.max(left, 0.05) * (1 + 0.14 * grab))
			S.drop:PivotTo(w.Space * CF(DROP + UP * (0.18 * math.sin(T * 3))) * ANG(0, 0.2 * math.sin(T * 1.3), 0))
			for i, p in S.dropBands do
				p.Color = Sets.Vivid(hue(i * 0.6 - T * 2.4), 0.9, 1)
			end
			S.dropCore.Color = now:Lerp(WHITE, 0.55 + 0.3 * grab)
			S.dropGlow.Color(now)
			S.dropGlow.Size(6.6 + 3 * grab + 0.4 * math.sin(T * 5))
		end
		S.shine.Parent.Position, S.shine.Color, S.shine.Brightness = w.P(DROP.X, DROP.Y, DROP.Z - 1.6), now, 1.1 * left
		S.glints.Enabled = left > 0 and T >= K.cross and not w.Calm
		S.sun.Enabled = back > 0.4
		S.sun.Parent.Position = workspace.CurrentCamera.CFrame.Position + V(0.52, 0.56, -0.65).Unit * 700
	end,

	Late = function(w, T, K) -- seven ribbons leave the bands and run onto his back
		local grown = 0.15 + 0.85 * smooth(span(T, K.grow, K.up - 0.1) / 0.85) -- as large as the pair is now (Grow.Swell)
		local light = 0
		for i, q in w.Set.ribbons do
			local head, tail = smooth(span(T, K.grow - 0.1 + 0.05 * i, K.grow + 0.4 + 0.05 * i)), smooth(span(T, K.up - 0.75 + 0.03 * i, K.up - 0.2 + 0.03 * i))
			local on = head > 0 and tail < 1
			light = math.max(light, if on then head * (1 - tail) else 0)
			q.r.Show(if on then 1 else 0)
			q.halo.Show(if on then 1 - tail else 0)
			if on then
				local a, r = rad(90 - (i - 4) * 24), 84.4 - 4.6 * (i - 0.5)
				local from, to = ARCH + V(math.cos(a) * r, math.sin(a) * r, 4), w.Space:PointToObjectSpace(w.Me.Torso.CFrame * w.new.Attach * (INTO[i] * grown))
				local function at(u) -- a bow from the arch, out and up and down into the wing
					return w.Space * (from:Lerp(to, u) + SWING[i] * (4 * u * (1 - u)))
				end
				local mid = tail + 0.6 * (head - tail)
				q.r.Through({ at(tail), at(mid), at(head) })
				for j, b in q.beams do -- broad at the arch, narrow where it goes in
					local a, z = if j < 4 then tail else mid, if j < 4 then mid else head
					b.Width0, b.Width1 = THICK[(j - 1) % 3 + 1] * (2.2 - 1.75 * a), THICK[(j - 1) % 3 + 1] * (2.2 - 1.75 * z)
					b.Transparency = ENDS[j]
				end
				q.at.WorldPosition = at(head)
				q.halo.Size(3.8 - 1.4 * head)
			end
		end
		if light > 0 then -- their colours on his back and on the stone
			w.Set.shine.Parent.Position = w.Me.Torso.CFrame * V(0, 2, 4)
			w.Set.shine.Color, w.Set.shine.Brightness = hue(T * 5):Lerp(WHITE, 0.35), 0.8 * light
		end
	end,

	Clean = function(w)
		w.Set.sun.Enabled, w.Set.glints.Enabled = false, false
	end,
})
