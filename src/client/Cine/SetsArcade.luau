--!nocheck
-- Cine/SetsArcade (2026-12-23; anew 2026-12-27 on Cine/WingStage; docs/SET_FILMS.md "9 Cyber Mecha", models: tools/art/wing_sets_arcade.py):
-- "The level". One place, a town like an old jumping game, asleep at night. He jumps out of a pipe, hops from block to block towards a gate as
-- high as a house, and knocks with his fist from below against the one hexagon that shines. The town lights up row by row, and the gate begins
-- to turn. Plates of six sides fly out of it and click onto his back, four rows of them; one beat, and he hangs before the gate.
local Flight = script.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))
local WingStage = require(script.Parent:WaitForChild("WingStage"))

local R = FXKit.recipe
local V, CF, ANG, rad, rgb = Vector3.new, CFrame.new, CFrame.Angles, math.rad, Color3.fromRGB
local smooth, span = Sets.Smooth, Sets.Span
local UP = Vector3.yAxis
local MINT, PINK, CYAN, GOLD, LILAC, INK, DARK = rgb(36, 220, 110), rgb(240, 72, 180), rgb(50, 180, 240), rgb(255, 180, 60), rgb(214, 198, 255), rgb(40, 32, 92), rgb(24, 18, 52)

WingStage.Poses({
	cybOut = { Waist = { -4, 10 }, Neck = { 10 }, LArm = { -40, 0, -30 }, RArm = { 168, 0, 16 }, LElbow = { 60 }, RElbow = { 10 }, LLeg = { 84, 0, -6 }, RLeg = { -16, 0, 6 }, LKnee = { -96 }, RKnee = { -40 } },
	cybHop = { Waist = { -8 }, Neck = { 16 }, LArm = { 116, 0, -16 }, RArm = { -56, 0, 24 }, LElbow = { 46 }, RElbow = { 36 }, LLeg = { -30 }, RLeg = { 76 }, LKnee = { -26 }, RKnee = { -98 } },
	cybTuck = { RootDrop = 0.3, Waist = { -26 }, Neck = { 26 }, LArm = { 18, 0, -58 }, RArm = { 18, 0, 58 }, LElbow = { 20 }, RElbow = { 20 }, LLeg = { 58, 0, -14 }, RLeg = { 48, 0, 14 }, LKnee = { -94 }, RKnee = { -88 } },
	cybReady = { RootDrop = 0.26, Waist = { -14 }, Neck = { 18 }, LArm = { -40, 0, -26 }, RArm = { 14, 0, 22 }, LElbow = { 30 }, RElbow = { 92 }, LLeg = { 56, 0, -12 }, RLeg = { 46, 0, 12 }, LKnee = { -88 }, RKnee = { -82 } },
	cybHit = { Waist = { 6 }, Neck = { 2 }, LArm = { -20, 0, -34 }, RArm = { 176, 0, 6 }, LElbow = { 40 }, RElbow = { 4 }, LLeg = { -8, 0, -4 }, RLeg = { 62, 0, 6 }, LKnee = { -12 }, RKnee = { -90 } },
	cybYes = { Waist = { 4, -14, 8 }, Neck = { 12, 10, 8 }, LArm = { -20, 0, -48 }, RArm = { 8, 0, 60 }, LElbow = { 90 }, RElbow = { 132 }, LLeg = { 10, 0, -14 }, RLeg = { 2, 0, 14 }, LKnee = { -18 }, RKnee = { -10 } },
	cybHang = { Waist = { 14, 8, -6 }, Neck = { 16, -8 }, LArm = { -6, 0, -74 }, RArm = { 150, 0, 50 }, LElbow = { 20 }, RElbow = { 16 }, LLeg = { 40, 0, -10 }, RLeg = { -14, 0, 10 }, LKnee = { -84 }, RKnee = { -30 } },
})

-- set space: he comes from +Z, the gate stands at -Z
local PIPE = V(0, 0, 47)
local STEPS = { V(0, 0, 34), V(0, 2, 22.7), V(0, 3.5, 11.3), V(0, 0, 0) } -- where he sets his feet
local UNDER = V(0, 0, -22) -- below the hexagon
local PRIZE = UNDER + V(0, 11.6, 0)
local GATE = V(0, 35, -68)
local HOP = 0.8 -- the share of a hop that he is in the air

-- the town: kind, x, z, foot, turn, tone. A tone: its wall and ledge by the light of its windows, and the two colours of those
local TONE = {
	near = { rgb(110, 86, 212), rgb(166, 146, 250), MINT, PINK },
	blue = { rgb(80, 100, 216), rgb(144, 168, 252), CYAN, GOLD },
	rose = { rgb(158, 80, 198), rgb(222, 162, 246), GOLD, MINT },
	far = { rgb(150, 112, 226), rgb(200, 172, 255), rgb(255, 160, 226), GOLD },
}
local TOWN = {
	{ "TowerC", -36, 38, -58, 0, "blue" }, { "TowerA", 46, 34, -56, 0, "near" }, { "TowerB", -54, 0, -30, 0, "rose" }, { "TowerC", 40, -4, -60, 0, "rose" }, { "TowerA", -48, -40, -46, 0, "near" }, { "TowerB", 56, -42, -26, 0, "blue" },
	{ "TowerC", -44, -78, -44, 0, "blue" }, { "TowerA", 52, -86, -40, 0, "near" }, { "TowerA", -94, -20, -34, 0, "far" }, { "TowerC", 92, -24, -40, 0, "far" }, { "TowerC", -86, -76, -40, 0, "rose" }, { "TowerB", 98, -84, -24, 0, "far" },
	{ "TowerB", -24, 96, -40, 0, "near" }, { "TowerA", 22, 104, -40, 0, "blue" }, { "TowerC", -62, 88, -50, 0, "far" }, { "TowerC", 62, 90, -50, 0, "rose" },
	{ "Skyline", -150, -180, -46, 0, "far" }, { "Skyline", 0, -190, -40, 0, "far" }, { "Skyline", 150, -180, -46, 180, "far" }, { "Skyline", -200, -40, -46, 90, "far" }, { "Skyline", 200, -40, -46, 90, "far" }, { "Skyline", 0, 190, -46, 0, "far" },
}

local NIGHT = { ClockTime = 10.3, Brightness = 1.3, ExposureCompensation = 0, FogEnd = 9000, Ambient = rgb(150, 140, 196), OutdoorAmbient = rgb(156, 146, 206), AtmosphereDensity = 0.2, AtmosphereColor = rgb(120, 92, 200), AtmosphereDecay = rgb(76, 46, 150) }
local LIT = { Brightness = 2.5, Ambient = rgb(110, 96, 180), OutdoorAmbient = rgb(126, 112, 204), AtmosphereColor = rgb(190, 150, 250), AtmosphereDecay = rgb(124, 84, 214) }

local function Build(w)
	local S = { town = {}, plates = {} }
	w.Sea(-42, 3, rgb(132, 104, 214), 1, V(0, 0, -40), 1)
	for _, h in TOWN do
		local m, tone = w.Prop("Arcade" .. h[1], CF(h[2], h[4], h[3]) * ANG(0, rad(h[5]), 0)), TONE[h[6]]
		local house = { far = (V(h[2], 0, h[3]) - PRIZE * V(1, 0, 1)).Magnitude, step = -1 }
		for i, key in { "TintWall", "TintLedge", "GlowWinA", "GlowWinB" } do
			house[i] = { Sets.Parts(m, key), if i < 3 then tone[i]:Lerp(INK, 0.74) else DARK, tone[i] }
		end
		table.insert(S.town, house)
	end
	-- the level: a block with the pipe, a block, two that float, the deck before the gate
	for _, z in { PIPE.Z, 36.2 } do
		Sets.Paint(Sets.Parts(w.Prop("ArcadeGround", CF(0, 0, z)), "Glow"), MINT)
	end
	for i = 0, 2 do
		local m = w.Prop("ArcadeHex", CF(PIPE + V(0, 0.9 + 1.7 * i, 0)) * ANG(rad(90), 0, 0))
		Sets.Paint(Sets.Parts(m, "GlowRing"), PINK)
		Sets.Parts(m, "TintPane")[1]:Destroy()
	end
	for i = 2, 3 do
		local m = w.Prop("ArcadeStep", CF(STEPS[i]))
		Sets.Paint(Sets.Parts(m, "GlowLine"), MINT)
		Sets.Paint(Sets.Parts(m, "GlowJet"), PINK)
	end
	local deck = w.Prop("ArcadePlaza", CF(0, 1.6, -26) * ANG(0, rad(30), 0))
	Sets.Paint(Sets.Parts(deck, "GlowJoint"), MINT)
	Sets.Paint(Sets.Parts(deck, "GlowPost"), PINK)
	-- the gate: a ring that turns, and a smaller one in it that turns the other way
	S.rings = {}
	for i, s in { 9, 4.6 } do
		local k = WingStage.Kit(w, "ArcadeHex")
		S.rings[i] = { kit = k, size = s, color = if i == 1 then PINK else MINT }
		k.TintPane.p.Transparency = i - 1
	end
	local function hexagon(ring, pane)
		local k = WingStage.Kit(w, "ArcadeHex")
		k.GlowRing.p.Color, k.TintPane.p.Color = ring, pane
		return k
	end
	S.prize = hexagon(rgb(190, 255, 226), rgb(90, 245, 160))
	S.prize.TintPane.p.Material, S.prize.TintPane.p.Transparency = Enum.Material.Neon, 0
	for i = 1, 8 do
		S.plates[i] = hexagon(if i % 4 < 2 then MINT else CYAN, rgb(120, 96, 240))
	end
	S.key = w.Light(24) -- what the hexagon throws on his face
	S.key.Color, S.key.Parent.Position = rgb(206, 255, 234), w.P(-2, 7, -28)
	return S
end

return WingStage.New({
	Slot = "Arcade", Tier = 9, Build = Build,
	SkyTurn = 90, -- its great ship stands beside the town, not behind the gate
	Light = NIGHT, Haze = rgb(150, 110, 220), Cloud = rgb(206, 176, 255), Grade = { Tint = rgb(250, 244, 255), Contrast = 0.1, Saturation = 0.1, In = 0.05 },
	Bed = "BedArcade", Cue = "CueArcade", Dust = LILAC,
	Arrive = function(u) -- he waits in the pipe until the clouds of the door are open, then up and out
		local v = span(u, 0.42, 1)
		return CF(PIPE:Lerp(STEPS[1], v) + UP * (4 * (1 - v) * smooth(u / 0.42) + 20 * v * (1 - v)))
	end,
	Walk = { STEPS[1], STEPS[4] }, WalkStep = 0.3,
	Touch = CF(UNDER), Floor = V(0, 0, -16), Hang = V(0, 25, -12), Leap = 10,
	Pose = { arrive = "cybOut", walkA = "cybHop", walkB = "cybTuck", reach = "cybReady", mine = "cybYes", hang = "cybHang" },
	Sound = { grab = "ArcadeCoin", answer = "CogTurn", grow = false },
	Shots = function(w)
		return {
			arrive = { Cam = { V(11.5, 3.6, 13), V(8.5, 4.2, 18) }, Look = { V(0, 6.6, 44), V(0, 4.6, 37) }, Mm = { 21, 25 }, Hand = 0.2 },
			cross = { Cam = { V(8, 12, 57), V(6, 9.5, 49) }, Look = { V(0, 15, -34), V(0, 14, -34) }, Mm = { 19, 21 }, Hand = 0.1 },
			touch = { Cam = { V(-6, 3.4, -38), V(-5.2, 3.8, -36.6) }, Look = { V(0.4, 7, -22), V(0.4, 6.9, -22) }, Mm = { 18.5, 19.5 }, Hand = 0.12 },
			answer = { Cam = { V(-8, 2.6, 2), V(-6.5, 3.8, 9) }, Look = { V(0, 24, -52), V(0, 22, -52) }, Mm = { 18, 20 }, Hand = 0.3 },
			grow = { Cam = { V(-6, 2.6, -1), V(-1.6, 3.6, 3) }, Look = { V(0, 5.4, -16), V(0, 6.8, -16) }, Mm = { 25, 20 }, Hand = 0.12 },
			hero = { Cam = { V(0.4, 21, 13), V(0, 24.5, 16) }, Look = WingStage.Beat(w, V(-5.6, 14.5, -14), V(-6.9, 27.5, -12)), Mm = { 24, 26 }, Hand = 0.1, Ease = "Out" },
		}
	end,
	Grow = {
		From = { V(-9, 34, -60), V(9, 36, -60), V(-14, 20, -60), V(14, 18, -60) }, Colors = { MINT, CYAN, rgb(140, 116, 250) }, Tint = MINT,
		Swell = function(u) -- in four steps, each a little too large before it sits
			local row = math.min(math.floor(u * 4), 3)
			return ({ 0.4, 0.6, 0.8, 1 })[row + 1] + 0.12 * (1 - smooth((u * 4 - row) / 0.6))
		end,
	},
	Cues = function(w, K, cue, sound, pose)
		sound(K.land - 0.7, "ArcadeJump", { Pitch = 0.9 })
		for i = 0, 2 do
			sound(K.cross + 0.6 * i, "ArcadeJump", { Pitch = 1 + 0.12 * i, Volume = 0.45 })
		end
		pose(K.grab - 0.24, "cybHit", 0.12)
		pose(K.grab + 0.01, "cybHit", 0.01) -- his fist stays up until he is down again
		pose(K.grab + 0.26, "cybYes", 0.16)
		cue(K.grab, { Shake = { 0.4, 0.2 }, Do = function()
			w.FX.Burst("ArcadeGrab", function()
				return FXKit.layers(R.twinkles(14), Sets.Core(4, 0.4))
			end, CF(w.P(PRIZE.X, PRIZE.Y, PRIZE.Z)), MINT, 1)
		end })
		cue(K.answer, { Do = function()
			Sets.Look({ Light = LIT }, 1.1)
		end })
		sound(K.answer + 0.05, "ArcadePower", { Pitch = 0.75, Volume = 0.5 })
		for i = 0, 3 do
			sound(K.grow + 0.25 * i * (K.up - K.grow - 0.1), "ArcadePower", { Pitch = ({ 0.89, 1, 1.125, 1.335 })[i + 1], Volume = 0.35 })
		end
	end,
	Step = function(w, T, K)
		local S, me = w.Set, w.Me
		if T >= K.cross and T < K.touch then -- three hops
			local q = 3 * span(T, K.cross, K.touch)
			local i = math.min(math.floor(q), 2)
			local u = math.min(1, (q - i) / HOP)
			me.Feet = w.Space * CF(STEPS[i + 1]:Lerp(STEPS[i + 2], u) + UP * (16 * u * (1 - u)))
		elseif T >= K.touch and T < K.answer - 0.12 then -- up to the hexagon, and down again
			local t = T - K.grab
			me.Feet += UP * (3.6 * math.max(0, 1 - (t / (if t < 0 then 0.24 else 0.3)) ^ 2))
		end

		-- the town wakes, the nearest houses first: walls and one half of the windows, then the other
		local run = (T - K.answer + 0.05) * 120
		for _, h in S.town do
			local step = math.floor(8 * math.clamp((run - h.far + 20) / 34, 0, 1) + 0.5)
			if step ~= h.step then
				h.step = step
				for i, q in ipairs(h) do
					Sets.Paint(q[1], q[2]:Lerp(q[3], math.clamp(step / 4 - (if i == 4 then 1 else 0), 0, 1)))
				end
			end
		end
		-- the gate
		local on, go = smooth(span(T, K.answer, K.answer + 0.7)), math.max(0, T - K.answer)
		local turn = 34 * (go - 0.5 * (1 - math.exp(-go / 0.5)))
		for i, r in S.rings do
			WingStage.PutAll(r.kit, w.Space * CF(GATE) * ANG(0, 0, rad(if i == 1 then turn else -1.6 * turn)), r.size)
			r.kit.GlowRing.p.Color = DARK:Lerp(r.color, on)
		end
		local pane = S.rings[1].kit.TintPane.p
		pane.Color, pane.Transparency = INK:Lerp(rgb(255, 190, 244), on), 0.05 + 0.5 * on
		-- the hexagon: it hangs there and shines, jumps when he hits it, and goes into his back when the plates come
		local hit = T - K.grab
		local at = PRIZE + UP * (0.25 * math.sin(T * 3) + (if hit > 0 then 2.4 * math.sin(math.min(hit * 9, math.pi)) * math.exp(-2 * hit) else 0))
		local home = smooth(span(T, K.grow - 0.3, K.grow + 0.15))
		w.Show(S.prize.box, home < 1)
		WingStage.PutAll(S.prize, w.Space * CF(at:Lerp(V(0, 4.4, -17.5), home)) * ANG(0, if hit > 0 then 2 * math.pi * smooth(hit / 0.5) else 0, 0), 0.6)
		S.key.Brightness = 1.6 * (1 - home)
		-- the plates: two a row, out of the gate onto the place where the row begins
		for i, p in S.plates do
			local row, side = (i - 1) // 2, if i % 2 == 0 then 1 else -1
			local due = K.grow + 0.25 * row * (K.up - K.grow - 0.1)
			local u = span(T, due - 0.5, due + 0.03)
			w.Show(p.box, u > 0 and u < 1)
			if u > 0 and u < 1 then
				WingStage.PutAll(p, CF((w.Space * (GATE + V(8 * side, 4 - 3 * row, 8))):Lerp(me.Torso.CFrame * V((1.6 + 2.3 * row) * side, 1.4 + 0.5 * row, 1.3), u * u) + UP * (9 * u * (1 - u))) * ANG(0, 0, 5 * u * side), 0.3)
			end
		end
		WingStage.Settle()
	end,
})
