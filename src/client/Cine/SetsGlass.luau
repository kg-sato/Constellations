--!nocheck
-- Cine/SetsGlass (2026-12-23; recut 2026-12-27 after the one template of the wing films, docs/WING_FILM_TEMPLATE.md; docs/SET_FILMS.md
-- "12 Astral Glass"): "The window". One place, the glass hall and the greatest round window there is. He glides in on a ray of coloured light and goes
-- over the glass floor between hanging panes, up to a loose one. His likeness in it has wings that he does not have, and lays its finger to his.
-- Without a sound the great window comes apart; its panes hang in the air and turn slowly. The nine from its middle fly to his back and set themselves
-- together, one after the other, and are his wings. What all wing films share is in Cine/WingStage.
local Flight = script.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))
local WingStage = require(script.Parent:WaitForChild("WingStage"))

local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local smooth, span = Sets.Smooth, Sets.Span
local rgb = Color3.fromRGB
local PI = math.pi
local AIR = Sets.Section(12, { ClockTime = 14, Brightness = 1.9 }) -- the light of section 12, from high behind the lens
local STARLIGHT, PALE, MINT = rgb(255, 246, 214), rgb(226, 244, 255), rgb(128, 210, 204)

WingStage.Poses({
	-- down the ray as down a slide, on both feet, his arms out
	glassRide = { RootDrop = 0.18, Root = { 6 }, Waist = { -10, 12 }, Neck = { 4, -10 }, LArm = { 34, 0, -84 }, RArm = { 18, 0, 78 }, LElbow = { 16 }, RElbow = { 22 }, LLeg = { 42, 0, -5 }, RLeg = { 12, 0, 8 }, LKnee = { -40 }, RKnee = { -56 } },
	glassSoft = { RootDrop = 0.24, Waist = { -14 }, Neck = { 12 }, LArm = { -18, 0, -56 }, RArm = { -18, 0, 56 }, LElbow = { 18 }, RElbow = { 18 }, LLeg = { 44, 0, -8 }, RLeg = { 28, 0, 8 }, LKnee = { -66 }, RKnee = { -56 } },
	-- on glass one walks as on ice that may not hold
	glassStepA = { RootDrop = 0.05, Waist = { -4, 8 }, Neck = { -8 }, LArm = { -22, 0, -72 }, RArm = { 34, 0, 30 }, LElbow = { 24 }, RElbow = { 18 }, LLeg = { 40, 0, -3 }, RLeg = { -24, 0, 3 }, LKnee = { -22 }, RKnee = { -18 } },
	glassStepB = { RootDrop = 0.05, Waist = { -4, -8 }, Neck = { -8 }, LArm = { 24, 0, -84 }, RArm = { -30, 0, 26 }, LElbow = { 18 }, RElbow = { 24 }, LLeg = { -24, 0, -3 }, RLeg = { 40, 0, 3 }, LKnee = { -18 }, RKnee = { -22 } },
	-- before the one he finds in the glass
	glassLean = { Waist = { -16 }, Neck = { 10, 0, 10 }, LArm = { -20, 0, -22 }, RArm = { 30, 0, 16 }, LElbow = { 18 }, RElbow = { 60 }, LLeg = { 14, 0, -6 }, RLeg = { -14, 0, 6 }, LKnee = { -18 }, RKnee = { -6 } },
	glassTouch = { Waist = { -8, 12 }, Neck = { 2, -8, 6 }, LArm = { -10, 0, -18 }, RArm = { 88, 0, 4 }, LElbow = { 20 }, RElbow = { 6 }, LLeg = { 14, 0, -6 }, RLeg = { -14, 0, 6 }, LKnee = { -18 }, RKnee = { -6 } },
	glassWonder = { Waist = { 4 }, Neck = { 14, 0, 6 }, LArm = { 20, 0, -40 }, RArm = { 20, 0, 40 }, LElbow = { 40 }, RElbow = { 40 }, LLeg = { 4, 0, -7 }, RLeg = { -3, 0, 7 }, LKnee = { -6 }, RKnee = { -4 } },
	glassGrow = { Waist = { 6 }, Neck = { 12 }, LArm = { 16, 0, -62 }, RArm = { 16, 0, 62 }, LElbow = { 10 }, RElbow = { 10 }, LLeg = { 2, 0, -10 }, RLeg = { -2, 0, 10 }, LKnee = { -5 }, RKnee = { -5 } },
	glassOpen = { Waist = { 16 }, Neck = { 12 }, LArm = { -20, 0, -64 }, RArm = { -20, 0, 64 }, LElbow = { 12 }, RElbow = { 12 }, LLeg = { -10, 0, -7 }, RLeg = { 6, 0, 8 }, LKnee = { -34 }, RKnee = { -14 } },
})

------------------------------------------------------------------------------------------------------------ places

local C, HALL, AWAY = V(0, 44, -57), CF(0, 0, 8) * ANG(0, PI, 0), CF(0, -700, 0) -- the middle of the window; the middle of the hall
local MID = { Heart = V(0, 0, 0), Petal = V(0, 11.04, 0), Shield = V(0, 24.75, 0), Dart = V(0, 32, 0), Arch = V(-4.341, 38.25, 0) } -- tools/art/wing_sets_glass.py, HOME
local DEEP = { Heart = 18, Petal = 15, Shield = 11, Dart = 9, Arch = 10 } -- how far into the hall a pane comes
local HUES = { rgb(255, 214, 120), rgb(255, 150, 136), rgb(255, 124, 212), rgb(190, 118, 255), rgb(122, 134, 255), rgb(84, 190, 255), rgb(96, 232, 226) } -- from the window's top round to its foot
-- the panes that hang in the hall before he comes: which, where, how it is turned, its place in HUES
local LOOSE = { { "Petal", V(17, 10, 38), 24, 40 }, { "Dart", V(-15, 11, 34), -30, 150 }, { "Petal", V(-27, 12, 12), -24, 70 } }
local GLASS, GLASSZ = CF(-16, 13.4, -15.95), -15.33 -- the one he finds himself in, and its face
local LENS = V(-5, 12.4, -6) -- where the picture before the glass begins
local TOUCH, FLOOR = CF(-16, 5.2, -13), V(0, 0.1, -6)
-- where the nine sit on his back: x, y, how far it is turned out; the first is the round one
local BACK = { { 2.1, 2.0, 35 }, { 4.7, 2.9, 62 }, { 2.0, -1.2, 140 }, { 4.4, -0.7, 115 } }
local RAY = { V(15, 47, 73), V(6, 0.1, 37) } -- the ray he comes in on

local function hue(deg)
	deg = math.abs((deg + 180) % 360 - 180) / 30
	local i = math.min(math.floor(deg), 5)
	return HUES[i + 1]:Lerp(HUES[i + 2], deg - i)
end

------------------------------------------------------------------------------------------------------------ panes

local function piece(w, name, cf) -- a pane; cf = where it hangs
	local q = WingStage.Kit(w, name)
	q.tint, q.home = Sets.Parts(q.box[1], "Tint"), cf
	return q
end
local function put(w, q, cf, k)
	if cf ~= q.at or k ~= q.k then
		q.at, q.k = cf, k
		WingStage.PutAll(q, w.Space * cf, k)
	end
end
local function clear(q, a) -- how see-through its glass is
	if q.a ~= a then
		q.a = a
		for _, p in q.tint do
			p.Transparency = a
		end
	end
end
-- when the window has come apart: every pane further out and into the hall, and turning about its own axis
local function hang(e, T, K)
	local t = math.max(0, T - K.answer)
	local u = 1 - (1 - math.min(t / 1.25, 1)) ^ 2.6
	local p = C + (e.home.Position - C) * (1 + 0.24 * u) + V(0, 3 * u, DEEP[e.kind] * u)
	return CF(p.X, math.max(p.Y, 8 * u), p.Z) * e.home.Rotation * ANG(0, e.way * (0.3 * u + 0.12 * t), 0)
end

------------------------------------------------------------------------------------------------------------ the set

local function build(w)
	local S = { panes = {}, loose = {}, before = {}, behind = {} }
	for _, a in { 62, -62, 180 } do -- the colonnades of section 12 stand round the hall: as he comes in the one at the door, then those at the window
		local at = CF(0, 74, 8) * ANG(0, rad(a), 0) * CF(0, 0, -130)
		local wall = w.Prop("PantheonColonnade", at * ANG(0, PI, 0), 0.7)
		table.insert(if math.abs(a) > 90 then S.behind else S.before, wall)
	end
	for _, q in { { "Puff1", V(31, 20, -131), 1 }, { "Puff2", V(-29, 26, -113), 1.1 }, { "Puff2", V(44, 8, -91), 1.3 }, { "Bank", V(85, -20, -207), 0.9 }, { "Bank", V(-110, -24, -232), 1 } } do
		w.Cloud(q[1], CF(q[2]), q[3], MINT)
	end
	Sets.Paint(Sets.Parts(w.Prop("GlassFrame", CF(C)), "Glow"), STARLIGHT)
	w.Prop("GlassFloor", HALL)
	for _, p in Sets.Parts(w.Prop("GlassLight", HALL)) do -- what falls through the window onto the floor
		p.Transparency = 0.5
	end
	for _, a in { 48, 74, 100, 126, 152, 180, 208, 234, 260, 286, 312 } do
		Sets.Paint(Sets.Parts(w.Prop("GlassRib", HALL * ANG(0, rad(a + 180), 0)), "Glow"), STARLIGHT)
	end
	local function pane(kind, a, turned)
		local home = CF(C) * ANG(0, 0, -rad(a)) * (if turned then ANG(0, PI, 0) else CFrame.identity) * CF(MID[kind])
		local e = piece(w, "Glass" .. kind, home)
		e.kind, e.way = kind, if #S.panes % 2 == 0 then 1 else -1
		if kind ~= "Heart" then
			Sets.Paint(e.tint, hue(if kind == "Arch" then a + (if turned then 5.6 else -5.6) else a))
		end
		clear(e, 0.34)
		table.insert(S.panes, e)
		return e
	end
	pane("Heart", 0).n = 0 -- the nine that become his wings: the round one and the eight round it
	for i = 0, 7 do
		pane("Petal", 45 * i).n = ({ 1, 3, 5, 7, 8, 6, 4, 2 })[i + 1]
		pane("Shield", 45 * i + 22.5)
		pane("Dart", 45 * i)
	end
	for i = 0, 15 do
		pane("Arch", 22.5 * i + 11.25, false)
		pane("Arch", 22.5 * i + 11.25, true)
	end
	for i, q in LOOSE do
		local e = piece(w, "Glass" .. q[1], CF(q[2]))
		Sets.Paint(e.tint, hue(q[4]))
		clear(e, 0.34)
		e.turn, e.way = rad(q[3]), if i % 2 == 0 then 1 else -1
		S.loose[i] = e
	end
	S.mirror = piece(w, "GlassShield", GLASS)
	Sets.Paint(S.mirror.tint, hue(200))
	local step = piece(w, "GlassPetal", CF(-16, 4.5, -9.85) * ANG(PI / 2, 0, 0)) -- he stands on this one before it
	Sets.Paint(step.tint, hue(90))
	clear(step, 0.2)
	put(w, step, step.home, 1)
	S.step = step
	S.deep = piece(w, "GlassDeep", AWAY) -- the depth behind the glass
	Sets.Paint(Sets.Parts(S.deep.box[1]), rgb(168, 176, 226))
	S.ring = w.Flow({ From = V(-1, 0, 0), To = V(1, 0, 0), W0 = 1, Speed = 0, Tile = 1, Alpha = 1, Tex = TX.ring, Side = Vector3.yAxis }) -- what runs over the glass from his fingertip
	S.ring.Color = ColorSequence.new(PALE)
	S.slide = w.Flow({ From = RAY[1]:Lerp(RAY[2], -0.4), To = RAY[2], W0 = 8, W1 = 9, Speed = 0.06, Tile = 60, Alpha = 0.35, Tex = TX.beamSoft })
	S.slide.Color = ColorSequence.new(HUES[3], HUES[6])
	S.rays = {} -- through the window down to the floor, in its colours
	for i, q in { { -27, 64, 6 }, { -12, 76, 1.2 }, { 11, 75, 0.8 }, { 26, 65, 1.6 }, { 30, 47, 3 } } do
		S.rays[i] = w.Flow({ From = V(q[1], q[2], -56), To = V(q[1] * 1.05, 0.2, 1.1 * q[2] - 57), W0 = 11, W1 = 17, Speed = 0.02, Tile = 90, Alpha = 0.8, Fade = 0.99, Tex = TX.beamSoft })
		S.rays[i].Color = ColorSequence.new(HUES[math.floor(q[3]) + 1])
	end
	S.halo = w.Flow({ From = V(-52, 44, -66), To = V(52, 44, -66), W0 = 104, Speed = 0, Tile = 104, Alpha = 1, Tex = TX.glow }) -- the light behind the open window
	S.halo.Color = ColorSequence.new(rgb(120, 190, 255))
	S.rim = w.Light(14)
	S.rim.Color = PALE
	return S
end

------------------------------------------------------------------------------------------------------------ the film

return WingStage.New({
	Slot = "Glass", Tier = 12, Build = build, Quake = false,
	Light = AIR.Light, Haze = AIR.Haze, Grade = AIR.Grade, Cloud = rgb(208, 240, 242), SkyTurn = 270,
	Bed = "BedGlass", Cue = "CueGlass", Dust = PALE,
	Sound = { land = "GlassStep", grab = "CrystalRing", answer = false, grow = false },
	Arrive = function(u)
		return CF(RAY[1]:Lerp(RAY[2], u))
	end,
	Walk = { RAY[2], V(-6, 0.1, 16) },
	Touch = TOUCH, Floor = FLOOR, Hang = V(0, 36.5, -8), Leap = 7,
	Pose = { arrive = "glassRide", land = "glassSoft", walkA = "glassStepA", walkB = "glassStepB", reach = "glassLean", mine = "glassWonder", leap = "glassRide", grow = "glassGrow", hang = "glassOpen" },
	Grow = { From = {}, Colors = { HUES[2], HUES[3], HUES[4], HUES[6], PALE }, Tint = PALE },
	Bits = { rgb(226, 158, 196), rgb(224, 196, 140), rgb(120, 168, 214) }, -- the plates of the floor: rose, sand, blue
	Shots = function(w, K, chest)
		local function after() -- the lens comes after him as he shoots up, a little later than he
			local u = 1 - (1 - span(w.Me.T or 0, K.up, K.up + 0.9)) ^ 2.2
			return w.P(-5 - 0.8 * u, 8 + 33.5 * u, -12)
		end
		return {
			arrive = { Cam = { V(13, 2.2, 13), V(11, 3, 19) }, Look = chest, Mm = { 22, 28 }, Hand = 0.15 },
			cross = { Cam = { V(13, 12, 66), V(9.5, 10, 60) }, Look = { V(-3, 22, -57), V(-3, 24, -57) }, Mm = 18.5, Hand = 0.1 },
			touch = { Cam = { LENS, V(-6, 12, -8) }, Look = { V(-15.4, 9.2, -15.85), V(-15.2, 8.9, -15.85) }, Mm = { 25, 28 }, Hand = 0.08 },
			answer = { Cam = { V(9, 3, 28), V(6, 4, 36) }, Look = { V(-2, 32, -57), V(-1, 33, -57) }, Mm = { 19, 20 }, Hand = 0.15 },
			grow = { Cam = { V(5.5, 2.4, 18), V(1.8, 3, 12.5) }, Look = { V(0, 11, -6), V(0, 8.4, -6) }, Mm = { 19, 20 }, Hand = 0.1 },
			hero = { Cam = { V(-7, 19, 18), V(-9, 33, 20) }, Look = after, Mm = 24, Hand = 0.1, Ease = "Out" },
		}
	end,
	Cues = function(w, K, cue, sound, act)
		local FX, S, me = w.FX, w.Set, w.Me
		w.twin, w.seen = me:Twin(w.Folder), Sets.Wings(12, w.Folder) -- his likeness, and the pair it wears
		for _, e in w.seen.all do
			e.p.LocalTransparencyModifier = 1
		end
		w.whole = K.grow + 0.66 * (K.up - K.grow - 0.1) -- the last pane sits, and they are wings
		for _, e in w.new.all do
			e.due = 0.66
		end
		act(K.grab - 0.3, "glassTouch", 0.28)
		act(K.grab + 0.01, "glassTouch", 0.1)
		cue(K.grab, { Do = function()
			FX.Burst("GlassTouch", function()
				return FXKit.layers(R.twinkles(16))
			end, CF(me.Hand.Position), PALE, 0.8)
		end })
		for _, e in S.panes do
			if e.n then
				e.due = w.whole - 0.04 - (w.whole - K.grow - 0.3) * (1 - e.n / 8)
			end
		end
		sound(K.grow, "GlassGather", { Land = w.whole - K.grow })
		cue(w.whole, { Do = function()
			FX.Burst("GlassWhole", function()
				return FXKit.layers(R.twinkles(18))
			end, me.Torso.CFrame * CF(0, 1, 1.6), HUES[3], 1.3)
		end })
		sound(K.up, "WingCrystal")
		cue(K.up, { Keep = true, Do = function() -- fine glass dust in the light from here on
			FX.Air({ tex = TX.twinkle, book = "loop", rate = 11, life = NumberRange.new(2.2, 3.8), size = FXKit.seq({ 0.3, 0.6, 0.3 }, 0.5), alpha = FXKit.fade(0.1, 0.25, 0.4), color = ColorSequence.new(HUES[1], HUES[3]), light = 1, influence = 0,
				speed = NumberRange.new(0.2, 1), spread = Vector2.new(180, 180), Box = V(56, 34, 46) })
		end })
	end,
	Step = function(w, T, K)
		local S, me = w.Set, w.Me
		local back = w.Space:ToObjectSpace(me.Torso.CFrame)
		for _, e in S.panes do
			local cf, k = if T < K.answer then e.home else hang(e, T, K), 1
			if e.n and T >= w.whole then
				cf = AWAY
			elseif e.n then
				local v = smooth(span(T, e.due - 0.75, e.due))
				if v > 0 then
					local b, s = BACK[math.ceil(e.n / 2)], if e.n % 2 == 1 then 1 else -1
					local to = back * (if b then CF(s * b[1], b[2], 1.5) * ANG(0, 0, -rad(s * b[3])) else CF(0, 0.8, 1.2))
					cf, k = cf:Lerp(to, v), 1 - (if b then 0.68 else 0.76) * v
				end
			end
			put(w, e, cf, k)
		end
		local t = math.max(0, T - K.answer)
		for _, e in S.loose do
			put(w, e, e.home * ANG(0, e.turn + e.way * 0.1 * T, 0), 1)
		end
		local aside = smooth(t / 1.2)
		local freed = smooth((T - K.answer + 0.12) / 1.1) -- as he leaps off, the pane he stood on dips, stands up and hangs in the hall like the others
		put(w, S.step, S.step.home:Lerp(CF(-23, 7.5, -13) * ANG(0, 0.45 - 0.1 * t, 0), freed) - V(0, 1.6 * math.sin(math.pi * math.min(1, 2 * freed)), 0), 1)
		put(w, S.mirror, GLASS:Lerp(CF(-31, 17, -26) * ANG(0, 0.7, 0), aside) * ANG(0, 0.1 * t, 0), 1) -- it makes room for him
		S.slide.Enabled = T < K.cross
		w.Show(S.behind, T < K.cross)
		w.Show(S.before, T >= K.cross)
		S.halo.Transparency = NumberSequence.new(1 - 0.5 * smooth(t))
		me.Look = if T >= K.cross and T < K.touch then w.P(-4, 30, -57) elseif T >= K.touch and T < K.answer then w.P(-16, 9.7, -20) else nil
		-- a light on his face: as he comes, on his likeness, and before the window
		local glass = T >= K.touch and T < K.answer - 0.18 -- (just before the cut: longer, and it lit the whole pane in the wide shot)
		S.rim.Parent.Position = if glass then w.P(-14.4, 10.6, -14) else me.Feet.Position + (if T < K.cross then V(1.5, 5.5, -6) else V(-3, 5, 7))
		S.rim.Brightness = if glass or T < K.cross then 1.6 elseif T >= K.grow then 1.1 else 0
	end,
	Late = function(w, T, K)
		local S, me = w.Set, w.Me
		local glass = T >= K.touch and T < K.answer - 0.14 -- (the cut; later, the depth behind the glass stood in the wide shot for one picture)
		if glass or T < 0.2 then
			local beat = 5 * math.sin(T * 3)
			w.seen:Pose(me.Torso.CFrame * w.seen.Attach, -4 + beat, 0, 0.5 * beat, 0)
		end
		if T < 0.2 and not glass then -- its picture is made while the cloud is still shut
			w.twin:Step(w.P(0, -300, 0), Vector3.yAxis, 0, w.seen)
		elseif glass then
			w.twin:Step(w.P(0, 0, GLASSZ), Vector3.zAxis, 0, w.seen)
		else
			w.twin:Step()
		end
		if T >= K.touch and T < K.grow then -- before the glass he has no wings: those he came in are out of sight
			w.old:Pose(w.Space * AWAY, 0, 0, 0, 0, 0.76)
		end
		clear(S.mirror, if glass then 0.88 else 0.34)
		local lens = if T < K.touch + 0.05 then LENS else w.Space:PointToObjectSpace(workspace.CurrentCamera.CFrame.Position) -- at the cut the camera still stands where it was
		put(w, S.deep, if glass then CF(lens + (GLASS.Position - lens) * 1.95) * ANG(0, PI, 0) else AWAY, 1.95) -- always as large as the pane is from here
		WingStage.Settle()
		local v = (T - K.grab) / 0.6
		S.ring.Enabled = v > 0 and v < 1
		if S.ring.Enabled then
			local hand, wide = w.Space:PointToObjectSpace(me.Hand.Position), 1 + 17 * (1 - (1 - v) ^ 2)
			S.ring.Attachment0.CFrame, S.ring.Attachment1.CFrame = CF(hand.X - wide / 2, hand.Y, GLASSZ + 0.12), CF(hand.X + wide / 2, hand.Y, GLASSZ + 0.12)
			S.ring.Width0, S.ring.Width1, S.ring.TextureLength, S.ring.Transparency = wide, wide, wide, NumberSequence.new(0.1 + 0.9 * v)
		end
	end,
	Clean = function(w)
		w.twin:Destroy()
		w.seen.Model:Destroy()
	end,
})
