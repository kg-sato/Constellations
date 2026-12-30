--!nocheck
-- Cine/SetsDawn (2026-12-25; made anew 2026-12-28 on Cine/WingStage; docs/SET_FILMS.md "16 First Light"): "The last night". One place, the
-- pearl plain of section 16 between its towers, in the last night. He sinks down with a small flame between his hands and carries it over the plain to
-- the sun, which lies dark and cold in its slot, as large as a hill. He sets the flame to its face: the sun catches fire and rises, and the morning
-- runs over the plain towards us, violet, rose, and then the daylight of the section. Its rays reach for his back and become his wings.
local Lighting = game:GetService("Lighting")
local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))
local WingStage = require(script.Parent:WaitForChild("WingStage"))

local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad, rgb = Vector3.new, CFrame.new, CFrame.Angles, math.rad, Color3.fromRGB
local smooth, span = Sets.Smooth, Sets.Span
local WHITE = Color3.new(1, 1, 1)
local FLAME, GOLD, PALE, ROSE = rgb(255, 170, 70), rgb(255, 206, 96), rgb(255, 240, 196), rgb(255, 140, 160)

WingStage.Poses({
	-- the flame between his hands
	dwnFlameA = { RootDrop = 0.04, Waist = { -10, 4 }, Neck = { -6 }, LArm = { 48, 0, 15 }, RArm = { 48, 0, -15 }, LElbow = { 58 }, RElbow = { 58 }, LLeg = { 32, 0, -3 }, RLeg = { -22, 0, 3 }, LKnee = { -20 }, RKnee = { -24 } },
	dwnFlameB = { RootDrop = 0.04, Waist = { -10, -4 }, Neck = { -2 }, LArm = { 48, 0, 15 }, RArm = { 48, 0, -15 }, LElbow = { 58 }, RElbow = { 58 }, LLeg = { -22, 0, -3 }, RLeg = { 32, 0, 3 }, LKnee = { -24 }, RKnee = { -20 } },
	dwnSink = { Waist = { -6 }, Neck = { -8 }, LArm = { 48, 0, 15 }, RArm = { 48, 0, -15 }, LElbow = { 58 }, RElbow = { 58 }, LLeg = { 20, 0, -5 }, RLeg = { -6, 0, 5 }, LKnee = { -40 }, RKnee = { -18 } },
	dwnDown = { RootDrop = 0.3, Waist = { -14 }, Neck = { 2 }, LArm = { 52, 0, 15 }, RArm = { 52, 0, -15 }, LElbow = { 58 }, RElbow = { 58 }, LLeg = { 64, 0, -8 }, RLeg = { 40, 0, 8 }, LKnee = { -92 }, RKnee = { -76 } },
	-- he stands beside the dark wall, half turned to us, and holds the flame out to it at his right
	dwnSet = { Root = { -4 }, RootDrop = 0.06, Waist = { -8, -20 }, Neck = { 6, 16, -4 }, LArm = { 12, 0, -40 }, RArm = { 82, 0, 40 }, LElbow = { 40 }, RElbow = { 6 }, LLeg = { 14, 0, -12 }, RLeg = { 8, 0, 14 }, LKnee = { -20 }, RKnee = { -14 } },
	dwnWonder = { Waist = { 8, -8 }, Neck = { 12, -10, 6 }, LArm = { 34, 0, -62 }, RArm = { 40, 0, 66 }, LElbow = { 40 }, RElbow = { 36 }, LLeg = { 12, 0, -12 }, RLeg = { -10, 0, 10 }, LKnee = { -18 }, RKnee = { -14 } },
	dwnFilled = { Waist = { 12 }, Neck = { 20 }, LArm = { 10, 0, -74 }, RArm = { 10, 0, 74 }, LElbow = { 12 }, RElbow = { 12 }, LLeg = { 4, 0, -13 }, RLeg = { -4, 0, 13 }, LKnee = { -8 }, RKnee = { -8 } },
	dwnHang = { Waist = { 14 }, Neck = { 12 }, LArm = { -14, 0, -70 }, RArm = { -14, 0, 70 }, LElbow = { 14 }, RElbow = { 14 }, LLeg = { -6, 0, -6 }, RLeg = { 26, 0, 7 }, LKnee = { -20 }, RKnee = { -60 } },
})

local SUN, SIZE = V(0, 0, -58), 0.42 -- its middle on the ground plane and its size (the model has a radius of 80)
local FRONT = SUN.Z + 39 * SIZE -- where its face stands towards him
local SKY = -12
local LOW, HIGH = 4, 37 -- how high its middle is while it sleeps, and in the morning
-- night, two steps of dawn, the morning: what lies over the colours of the plain and its towers, over the sun, over the light in the towers
local PLAIN = { rgb(116, 108, 206), rgb(168, 118, 214), rgb(255, 164, 180), WHITE }
local DISC = { rgb(96, 92, 220), rgb(255, 108, 60), rgb(255, 176, 104), WHITE }
local LAMPS = { rgb(92, 72, 150), rgb(108, 64, 120), rgb(120, 74, 62), rgb(255, 240, 206) }
local AIR = Sets.Section(16, { ClockTime = 12.5, Brightness = 1.7, Ambient = rgb(196, 182, 216), OutdoorAmbient = rgb(196, 182, 216) }) -- the daylight of section 16; its sun stands higher here, so the shadows do not jump as it goes up, and more light in the shade: the towers turn their backs to it
local NIGHT = table.clone(AIR.Light)
NIGHT.Brightness, NIGHT.AtmosphereDensity, NIGHT.Ambient, NIGHT.OutdoorAmbient, NIGHT.ColorShift_Top = 0, 0, rgb(176, 166, 224), rgb(176, 166, 224), Color3.new()
local LATE = { 3, 2, 1, 0, 1, 2 } -- the six bands of the plain, from its far edge to behind the lens: how far each lies from the sun
local COLD, EMBER, HOT = rgb(34, 16, 52), rgb(190, 44, 30), rgb(246, 104, 34) -- the cracks in the sleeping sun
local TIPS = { "A0_3", "A1_3", "B0_3", "C0_2" } -- the bones of a wing that the rays reach for

local function between(list, v) -- v = 0 to 3
	local i = math.clamp(math.floor(v), 0, #list - 2)
	return list[i + 1]:Lerp(list[i + 2], v - i)
end

local function build(w)
	local S = { bands = {}, towers = {}, skies = {}, beams = {}, rays = {}, behind = {} }
	local function quiet(p) -- a large face takes a quiet skin: neon would bloom
		p.Material, p.Color = Enum.Material.SmoothPlastic, WHITE
		return p
	end
	local plain = w.Prop("DawnPlain", CF())
	for i, key in { "BandA", "BandB", "BandC", "BandD", "BandE", "BandF" } do
		S.bands[i] = Sets.Parts(plain, key)[1]
	end
	for i, at in { V(-100, 24, -44), V(100, 20, -44), V(0, 0, 158) } do -- the section's towers on both sides, their feet under the plain; the third stands behind him as he comes down
		local towers = w.Prop("RadiantWall", CFrame.lookAt(at, V(at.X * 0.08, at.Y, -44)), 0.7)
		for _, p in Sets.Parts(towers) do
			table.insert(S.towers, { p = p, runs = if p.Name:find("Glow") then LAMPS else PLAIN })
		end
		if i == 3 then
			S.behind[1] = towers
		end
	end
	for i, name in { "DawnNight", "DawnRose" } do -- behind them the section's own sky
		S.skies[i] = quiet(Sets.Parts(w.Prop(name, CF(0, 0, -120)))[1])
	end
	S.stars = Sets.Parts(w.Prop("DawnStars", CF(0, 0, -120)))
	S.first = w.Flow({ From = V(-170, 6, -150), To = V(170, 6, -150), Side = Vector3.yAxis, W0 = 130, Speed = 0, Tile = 340, Alpha = 1, Tex = TX.glow }) -- the first light behind the edge of the plain
	S.first.Color = ColorSequence.new(rgb(255, 112, 104))
	S.sun = w.Prop("DawnSun", CF(SUN), SIZE)
	S.veins = Sets.Parts(S.sun, "GlowVein")
	S.disc, S.crown = Sets.Parts(S.sun, "Disc")[1], Sets.Parts(S.sun, "Rays")[1]
	S.crust = WingStage.Kit(w, "DawnCrust") -- its skin where he stands: stones with cracks, only seen close
	WingStage.PutAll(S.crust, w.Space * CF(SUN.X, 0, FRONT), 1)
	WingStage.Settle()
	S.halo = w.Flow({ From = V(-1, 0, 0), To = V(1, 0, 0), W0 = 190, Speed = 0, Tile = 190, Alpha = 0.3, Tex = TX.glow })
	for i = 1, 9 do -- long rays from behind the risen sun
		local a = rad(40 * i + 8 * (i % 3))
		local way, long = V(math.sin(a), math.cos(a), 0), i % 2 == 0
		S.beams[i] = w.Flow({ From = SUN + V(0, HIGH, -10) + way * 22, To = SUN + V(0, HIGH, -8) + way * (if long then 100 else 130), W0 = 9, W1 = if long then 24 else 36, Tex = TX.beamSoft, Tile = 200, Speed = 0, Alpha = 0.5, Fade = 1 })
		S.beams[i].Color = ColorSequence.new(PALE)
	end
	for i = 1, 8 do -- the rays that reach for his back
		S.rays[i] = w.Flow({ From = V(-1, 0, 0), To = V(1, 0, 0), W0 = 4.5, W1 = 0.9, Tex = TX.beamSoft, Tile = 60, Speed = 0.8, Alpha = 0.1 })
		S.rays[i].Color, S.rays[i].Enabled = ColorSequence.new(if i % 3 == 0 then ROSE else GOLD, PALE), false
	end
	S.pool = w.Flow({ From = V(-1, 0, FRONT), To = V(1, 0, FRONT), Side = Vector3.yAxis, W0 = 1, Speed = 0, Tile = 1, Alpha = 1, Tex = TX.glow }) -- the fire's light on the sun's face
	S.pool.Color = ColorSequence.new(FLAME)
	S.glow, S.key = w.Light(17), w.Light(44)
	return S
end

return WingStage.New({
	Slot = "Dawn", Tier = 16, Build = build,
	Haze = rgb(70, 60, 140), Cloud = PLAIN[1], Dust = rgb(170, 146, 200), Light = NIGHT, Grade = AIR.Grade,
	Bed = "BedDawn", Cue = "CueDawn", Sound = { land = "MoonStep", grab = "FireBowl", answer = "FireWings", grow = "SparkleRise" },
	Pose = { arrive = "dwnSink", land = "dwnDown", walkA = "dwnFlameA", walkB = "dwnFlameB", reach = "dwnSet", mine = "dwnWonder", leap = "dwnHang", grow = "dwnFilled", hang = "dwnHang" },
	WalkStep = 0.26,
	Arrive = function(u)
		return CF(0, 9 * (1 - u) ^ 1.4, 26)
	end,
	Walk = { V(0, 0, 26), V(0, 0, 6) }, Touch = CF(0, 0, FRONT + 3.1) * ANG(0, rad(52), 0), Floor = V(0, 0, -20), Hang = V(0, 30, -12),
	Grow = { From = { V(-16, 36, FRONT), V(16, 38, FRONT), V(-9, 24, FRONT + 1), V(9, 26, FRONT + 1) }, Colors = { PALE, GOLD, ROSE }, Tint = PALE,
		Swell = function(u)
			return 0.3 + 0.7 * smooth(span(u, 0.2, 0.85))
		end,
		Each = function(e, u)
			e.p.Transparency = 1 - (1 - (e.trans or 0)) * smooth(span(u, 0.25, 0.6))
		end },
	Bits = { rgb(226, 206, 222), rgb(232, 150, 176), rgb(232, 168, 62) }, -- pearl, rose and gold, as the plain
	Shots = function(w, K, chest)
		local function rise() -- the lens looks after him on his way up
			local y = w.Me.Feet.Position.Y - w.Space.Y
			return w.P(-4.6 - 0.033 * y, 15 + 0.57 * y, -15)
		end
		return {
			arrive = { Cam = { V(3.4, 3.2, 10), V(2, 3.8, 13) }, Look = if w.Calm then V(0, 5.5, 26) else chest, Mm = { 26, if w.Calm then 26 else 34 }, Soft = 0.1, Hand = 0.12 },
			cross = { Cam = { V(9, 9, 50), V(6.5, 7, 43) }, Look = { V(-1, 14, -40), V(-1, 13, -40) }, Mm = { 20, 22 }, Hand = 0.08 },
			touch = { Cam = { V(-8.6, 4.8, FRONT + 3), V(-7.8, 4.6, FRONT + 3.4) }, Look = { V(0.4, 3.5, FRONT + 1.4), V(0.4, 3.6, FRONT + 1.3) }, Mm = { 21, 24 }, Hand = 0.12 },
			answer = { Cam = { V(-13, 3, 5), V(-9, 4.2, 13) }, Look = { V(0, 18, -50), V(0, 24, -50) }, Mm = { 19, 19 }, Hand = 0.25 },
			grow = { Cam = { V(-6, 2.6, -5), V(-1.6, 3.6, -1) }, Look = { V(0, 5.6, -20), V(0, 7.4, -20) }, Mm = { 25, 20 }, Hand = 0.1 },
			hero = { Cam = { V(-8, 21, 11), V(-8.8, 24, 14) }, Look = rise, Mm = { 24, 25 }, Hand = 0.08, Ease = "Out" },
		}
	end,
	Cues = function(w, K, cue, sound)
		local FX = w.FX
		w.spot = V(0.9, 3.7, FRONT) -- where on the sun he sets the flame: where his hand is, see Late
		w.flame, w.blaze = FX.Fire(1, { Size = 0.55, Color = FLAME, Wake = 0.2 }), FX.Fire(2, { Size = 2.4, Color = FLAME, Wake = 0.4 })
		cue(K.grab, { Do = function()
			FX.Chunks({ At = w.Space * w.spot, N = 12, R = 0.4, Dir = V(0, 0.6, 1), Spread = 0.8, Speed = 9, Size = { 0.08, 0.2 }, Life = 0.6, G = 14, Glow = true, Colors = { FLAME, PALE } })
		end })
		cue(K.answer, { Keep = true, Do = function(film)
			Sets.Look({ Light = AIR.Light }, if film.T > K.answer + 0.3 then 0 else 1.3)
		end })
		cue(K.grow, { Keep = true, Do = function()
			Sets.Look({ Haze = AIR.Haze })
		end })
	end,
	Step = function(w, T, K)
		local S, me = w.Set, w.Me
		me.Grounded = T >= K.land
		-- the morning: 0 night, 3 full day; it reaches the bands of cloud one after the other
		local function morning(late)
			return 3 * smooth(span(T, K.answer - 0.05 + 0.1 * late, K.answer + 1.15 + 0.1 * late))
		end
		local v = morning(0)
		local y = LOW + (HIGH - LOW) * smooth(span(T, K.answer + 0.1, K.answer + 1.4)) + 7 * smooth(span(T, K.up, K.hero + 1.4)) -- and a little on with him
		local close = T >= K.touch and T < K.answer - 0.14
		w.Show(S.crust.box, close)
		S.sun:PivotTo(w.Space * CF(SUN + V(0, y, if close then -1.35 else 0))) -- close by, its skin lies before it
		for i = 1, 7 do -- the fire runs into the cracks, from his hand outward
			local hot = smooth(span(T, K.grab - 0.12 + 0.06 * i, K.grab + 0.1 + 0.07 * i))
			local warm = if i <= 2 then 0.35 * smooth(span(T, K.touch, K.grab)) / i else 0
			S.crust["GlowCrack" .. i].p.Color = COLD:Lerp(EMBER, math.max(warm, math.min(2 * hot, 1))):Lerp(HOT:Lerp(PALE, 0.85 / i ^ 0.8), math.max(2 * hot - 1, 0))
		end
		S.disc.Color = between(DISC, v)
		S.crown.Transparency = 1 - smooth(span(v, 2, 3))
		S.halo.Attachment0.Position, S.halo.Attachment1.Position = SUN + V(-95, y, -10), SUN + V(95, y, -10)
		S.halo.Color = ColorSequence.new(rgb(52, 50, 120):Lerp(rgb(255, 176, 96), math.min(v / 2.5, 1)))
		for _, b in S.beams do
			b.Enabled = T >= K.grow - 0.12
		end
		-- the skies go over into each other; what is covered is not drawn
		S.skies[1].Transparency = if v >= 2 then 1 else 0
		S.skies[2].Transparency = if v >= 2 then v - 2 else 1 - (v / 2) ^ 0.8
		for i, p in S.stars do -- they twinkle by turns and go out with the night
			p.Color = rgb(150, 150, 226):Lerp(rgb(255, 246, 232), 0.55 + 0.45 * math.sin(T * 2.6 + 2.4 * i))
			p.Transparency = math.min(v / 1.2, 1)
		end
		S.first.Transparency = NumberSequence.new(math.min(1, 0.5 - 0.12 * span(T, 0, K.touch) + 0.55 * v / 2))
		for _, p in S.veins do -- the last light in its cracks: it breathes; from the flame on it runs outward; the morning closes them
			local i = tonumber(p.Name:sub(-1))
			local hot = smooth(span(T, K.grab + 0.12 * i, K.grab + 0.3 + 0.14 * i))
			p.Color = rgb(150, 44, 52):Lerp(rgb(226, 86, 50), 0.4 + 0.3 * math.sin(T * 1.8 - i)):Lerp(rgb(255, 226 - 24 * i, 184 - 34 * i), hot)
			p.Transparency = if close then 1 else smooth(span(v, 1.1, 2))
		end
		for i, p in S.bands do
			p.Color = between(PLAIN, morning(LATE[i]))
		end
		for _, q in S.towers do
			q.p.Color = between(q.runs, morning(1))
		end
		w.Show(S.behind, T < K.cross)
		Lighting.FilmSky.SkyboxOrientation = V(SKY, 0, 0) -- the painted sun of the section stands behind this one, not over it
		S.key.Parent.CFrame = me.Feet * (if close then CF(-3, 7, -8) elseif T < K.cross then CF(4, 6, -9) elseif T < K.touch then CF(4, 7, 10) else CF(5, 7, -10))
		S.key.Color, S.key.Brightness = rgb(150, 170, 255):Lerp(rgb(255, 226, 190), math.min(v / 2, 1)), 0.4 + 0.15 * v
	end,
	Late = function(w, T, K)
		local S, me = w.Set, w.Me
		-- the flame: between his hands, in his hand, then a fire on the sun's face
		local torso, set = me.Torso.CFrame, smooth(span(T, K.grab - 0.3, K.grab))
		local hand = w.Space:PointToObjectSpace(me.Hand.CFrame * V(0, if me.Hand.Name == "Right Arm" then -1.3 else -0.6, 0))
		if T < K.grab then
			w.spot = V(hand.X, hand.Y + 0.3, FRONT)
		end
		local palm = if T < K.touch then torso * V(0, 0.15, -1.55) else w.Space * (hand + V(0, 0.4, 0)):Lerp(w.spot or hand, set)
		local breath = 0.15 * math.sin(T * 23) + 0.2 * math.sin(T * 37)
		w.flame.Set(palm, T < K.grab, nil)
		local burns = T >= K.grab and T < K.answer + 0.5
		w.blaze.Set(w.Space * ((w.spot or hand) + V(0, 0.6, 0.6)), burns, nil)
		local wide = 7 * smooth(span(T, K.touch, K.touch + 0.3)) + 17 * smooth(span(T, K.grab, K.answer)) + 22 * smooth(span(T, K.answer, K.answer + 0.6))
		S.pool.Enabled = T >= K.touch and T < K.answer + 1.1
		if S.pool.Enabled then
			S.pool.Attachment0.Position, S.pool.Attachment1.Position = w.spot + V(-wide / 2, 0, 0.15), w.spot + V(wide / 2, 0, 0.15)
			S.pool.Width0, S.pool.Width1, S.pool.TextureLength = wide, wide, wide
			S.pool.Transparency = NumberSequence.new(0.35 + 0.65 * math.floor(span(T, K.answer + 0.3, K.answer + 1) * 20 + 0.5) / 20)
		end
		local far = T >= K.grab
		S.glow.Parent.Position = if far then w.Space * (w.spot + V(-0.6, 1, 3)) else palm + V(0, 0.9, 0) + torso.LookVector * 1.2
		S.glow.Color, S.glow.Range = FLAME, if far then 17 + 16 * span(T, K.grab, K.answer) else 17
		S.glow.Brightness = if T < K.answer + 0.5 then 1.1 + breath + (if far then 1.2 * span(T, K.grab, K.answer) else 0) else 0
		-- the rays: from the sun to the tips of what grows on his back
		local on = T >= K.grow and T < K.up
		for i, b in S.rays do
			b.Enabled = on
			if on then
				local side, n = if i % 2 == 1 then -1 else 1, (i + 1) // 2 -- he faces the lens: his right is at -X
				local tip = Sets.OnBone(w.new.Model, (if side < 0 then "WingR_" else "WingL_") .. TIPS[n], Vector3.zero, 1) or torso.Position
				local shows = smooth(span(T, K.grow + 0.06 * i, K.grow + 0.06 * i + 0.3)) * (1 - smooth(span(T, K.up - 0.35, K.up - 0.05)))
				b.Attachment0.Position, b.Attachment1.Position = SUN + V(side * (5 + 5 * n), HIGH + 14 - 9 * n, 39 * SIZE - 2), w.Space:PointToObjectSpace(tip)
				local a = 1 - math.floor(0.9 * shows * 20 + 0.5) / 20
				b.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.35, a), NumberSequenceKeypoint.new(1, a) }) -- it comes out of the sun without an edge
			end
		end
	end,
	Clean = function(w)
		w.flame.Set(w.P(0, -60, 0), false)
		w.blaze.Set(w.P(0, -60, 0), false)
	end,
})
