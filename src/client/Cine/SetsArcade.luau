--!nocheck
-- Cine/SetsArcade (2026-12-23; anew 2026-12-27 on Cine/WingStage; docs/SET_FILMS.md "9 Cyber Mecha", models: tools/art/wing_sets_arcade.py):
-- "The level". One place, a town like an old jumping game, asleep at night. He jumps out of a pipe, hops from block to block towards a gate as
-- high as a house, and knocks with his fist from below against the one hexagon that shines. The town lights up row by row, and the gate begins
-- to turn. Plates of six sides fly out of it and click onto his back, four rows of them; one beat, and he hangs before the gate.
local Flight = script.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local Shine = require(Flight:WaitForChild("Shine"))
local Sets = require(script.Parent:WaitForChild("Sets"))
local WingStage = require(script.Parent:WaitForChild("WingStage"))

local R = FXKit.recipe
local Lighting = game:GetService("Lighting")
local V, CF, ANG, rad, rgb = Vector3.new, CFrame.new, CFrame.Angles, math.rad, Color3.fromRGB
local smooth, span = Sets.Smooth, Sets.Span
local UP, WHITE = Vector3.yAxis, Color3.new(1, 1, 1)
local MINT, PINK, CYAN, GOLD, LILAC, INK, DARK = rgb(36, 220, 110), rgb(222, 96, 200), rgb(50, 180, 240), rgb(255, 180, 60), rgb(214, 198, 255), rgb(40, 32, 92), rgb(48, 40, 96)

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

-- the town: kind, x, z, foot, turn, the two colours of its windows
local TOWN = {
	{ "TowerC", -34, 36, -58, 0, CYAN, GOLD }, { "TowerA", 44, 32, -50, 0, MINT, PINK }, { "TowerB", -46, -2, -34, 90, GOLD, MINT }, { "TowerC", 38, -6, -60, 0, MINT, CYAN },
	{ "TowerA", -46, -42, -46, 0, MINT, PINK }, { "TowerB", 50, -46, -26, 0, CYAN, GOLD }, { "TowerC", -44, -86, -44, 0, PINK, CYAN }, { "TowerA", 50, -92, -40, 0, GOLD, MINT },
	{ "TowerB", -26, 84, -40, 0, MINT, PINK }, { "TowerA", 26, 92, -40, 0, CYAN, GOLD },
}
-- and round it the walls of section 9: x, z, height of the middle, size
local WALLS = { { -92, -10, 40, 0.62 }, { 92, -10, 40, 0.62 }, { -74, -168, 34, 0.62 }, { 74, -168, 34, 0.62 }, { 0, 150, 30, 0.62 } }

local AIR = Sets.Section(9, { ClockTime = 16, Brightness = 2.2 }) -- the light of section 9, the sun low from the left
local NIGHT = table.clone(AIR.Light)
NIGHT.Brightness, NIGHT.AtmosphereColor = 1.5, rgb(70, 130, 180)
local ASLEEP = rgb(150, 142, 196) -- what the plates of a dark house keep of their colours

local function Build(w)
	local S = { town = {}, plates = {} }
	-- far below: streets with their lamps, a few clouds over them
	local streets = w.Prop("ArcadeStreets", CF(0, -62, 0))
	table.insert(S.town, { { { streets:FindFirstChild("ArcadeStreets", true) }, ASLEEP, WHITE }, { Sets.Parts(streets, "GlowRoadA"), rgb(20, 130, 110), MINT }, { Sets.Parts(streets, "GlowRoadB"), rgb(150, 84, 60), GOLD }, far = 40, step = -1 })
	for i, q in { V(-25, -36, 14), V(24, -40, 2), V(-34, -38, -52), V(40, -36, 40) } do
		w.Cloud(if i % 2 == 0 then "Wad1" else "Wad2", CF(q) * ANG(0, i, 0), 2.2, rgb(150, 122, 222))
	end
	for _, h in TOWN do
		local m = w.Prop("Arcade" .. h[1], CF(h[2], h[4], h[3]) * ANG(0, rad(h[5]), 0))
		local house = { far = (V(h[2], 0, h[3]) - PRIZE * V(1, 0, 1)).Magnitude, step = -1 }
		house[1] = { { m:FindFirstChild(m.Name, true) }, ASLEEP, WHITE }
		house[2], house[3] = { Sets.Parts(m, "GlowWinA"), DARK, h[6] }, { Sets.Parts(m, "GlowWinB"), DARK, h[7] }
		table.insert(S.town, house)
	end
	for _, q in WALLS do
		local at = V(q[1], q[3], q[2])
		local m = w.Prop("MothershipHull", CFrame.lookAt(at, V(0, q[3], if math.abs(q[2]) < 40 then q[2] else -30)), q[4])
		local wall = { far = (at * V(1, 0, 1) - PRIZE * V(1, 0, 1)).Magnitude + 20, step = -1 }
		wall[1], wall[2] = { { m:FindFirstChild("MothershipHull", true) }, ASLEEP, WHITE }, { { m:FindFirstChild("MothershipHullGlow", true) }, DARK, MINT }
		table.insert(S.town, wall)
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
	for i = 0, 5 do -- the light of its six lamps on the floor and round them; the front ones light what is near
		local a = rad(60 * i + 30)
		local at = V(30.9 * math.sin(a), 0, -26 + 30.9 * math.cos(a))
		local pool = WingStage.Pool(w, at + V(0, 0.06, 0), 13, PINK)
		Shine.Halo(pool.Parent, { Color = PINK, Size = 7, Alpha = 0.55, Offset = V(0, 2.4, 0) })
		if at.Z > -20 then
			local l = w.Light(14)
			l.Color, l.Brightness, l.Parent.Position = PINK, 1.6, w.P(at.X, 4.4, at.Z)
		end
	end
	-- the gate: a ring that turns, and a smaller one in it that turns the other way
	S.rings = {}
	for i, s in { 9, 4.6 } do
		local k = WingStage.Kit(w, if i == 1 then "ArcadeGate" else "ArcadeHex")
		S.rings[i] = { kit = k, size = s, color = if i == 1 then rgb(168, 60, 140) else MINT } -- as Neon it shines magenta, as bright as the green
		k.TintPane.p.Transparency = i - 1
	end
	local function hexagon(ring, pane)
		local k = WingStage.Kit(w, "ArcadeHex")
		k.GlowRing.p.Color, k.TintPane.p.Color = ring, pane
		return k
	end
	S.prize = hexagon(rgb(190, 255, 226), WHITE)
	S.prize.TintPane.p.Transparency = 1 -- its pane is a model of its own: seven hexagons, brightest in the middle
	S.pane = WingStage.Kit(w, "ArcadePrize")
	S.halo = Shine.Halo(S.pane.GlowA.p, { Color = MINT, Size = 9, Alpha = 0.4 })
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
	Light = NIGHT, Haze = AIR.Haze, Cloud = rgb(206, 176, 255), Grade = AIR.Grade,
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
				return FXKit.layers(R.twinkles(14), Sets.Core(4, 0.4), R.ring(2, 9, 0.45))
			end, CF(w.P(PRIZE.X, PRIZE.Y - 1.6, PRIZE.Z)), MINT, 1) -- where his fist meets it
		end })
		cue(K.answer, { Do = function()
			Sets.Look({ Light = AIR.Light }, 1.1)
		end })
		sound(K.answer + 0.05, "ArcadePower", { Pitch = 0.75, Volume = 0.5 })
		for i = 0, 3 do
			sound(K.grow + 0.25 * i * (K.up - K.grow - 0.1), "ArcadePower", { Pitch = ({ 0.89, 1, 1.125, 1.335 })[i + 1], Volume = 0.35 })
		end
	end,
	Step = function(w, T, K)
		local S, me = w.Set, w.Me
		if not w.lat then -- the sun behind the lens that looks at the gate
			w.lat, Lighting.GeographicLatitude = Lighting.GeographicLatitude, 36
		end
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
					Sets.Paint(q[1], q[2]:Lerp(q[3], math.clamp(step / 4 - (if i == 3 then 1 else 0), 0, 1)))
				end
			end
		end
		-- the gate
		local on, go = smooth(span(T, K.answer, K.answer + 0.7)), math.max(0, T - K.answer)
		local turn = 34 * (go - 0.5 * (1 - math.exp(-go / 0.5)))
		for i, r in S.rings do
			WingStage.PutAll(r.kit, w.Space * CF(GATE) * ANG(0, 0, rad(if i == 1 then turn else -1.6 * turn)), r.size)
			r.kit.GlowRing.p.Color, r.kit[""].p.Color = DARK:Lerp(r.color, on), ASLEEP:Lerp(LILAC, on)
		end
		local pane = S.rings[1].kit.TintPane.p
		pane.Color, pane.Transparency = INK:Lerp(rgb(255, 190, 244), on), 0.05 + 0.5 * on
		-- the hexagon: it hangs there and shines, jumps when he hits it, and goes into his back when the plates come
		local hit = T - K.grab
		local at = PRIZE + UP * (0.25 * math.sin(T * 3) + (if hit > 0 then 2.4 * math.sin(math.min(hit * 9, math.pi)) * math.exp(-2 * hit) else 0))
		local home = smooth(span(T, K.grow - 0.3, K.grow + 0.15))
		w.Show(S.prize.box, home < 1)
		w.Show(S.pane.box, home < 1)
		local stand = w.Space * CF(at:Lerp(V(0, 4.4, -17.5), home)) * ANG(0, if hit > 0 then 2 * math.pi * smooth(hit / 0.5) else 0, 0)
		WingStage.PutAll(S.prize, stand, 0.6)
		WingStage.PutAll(S.pane, stand, 0.6)
		local function knock(late) -- the knock runs through its hexagons from the middle to the rim
			local t = hit - late
			return if t > 0 then math.exp(-5 * t) else 0
		end
		local calm = 0.74 + 0.06 * math.sin(T * 4)
		S.pane.GlowA.p.Color = rgb(120, 214, 190):Lerp(WHITE, calm + (1 - calm) * knock(0))
		S.pane.GlowB.p.Color = rgb(96, 190, 176):Lerp(WHITE, 0.7 * calm + (1 - 0.7 * calm) * knock(0.1))
		S.prize.GlowRing.p.Color = MINT:Lerp(WHITE, 0.35 + 0.65 * knock(0.2))
		S.halo.Show(0.8 * calm + 0.4 * knock(0.05))
		S.halo.Size(9 + 5 * knock(0.05))
		S.key.Brightness = (0.7 + 0.7 * knock(0)) * (1 - home) -- more, and his face is a white patch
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
	Clean = function(w)
		Lighting.GeographicLatitude = w.lat or Lighting.GeographicLatitude
	end,
})
