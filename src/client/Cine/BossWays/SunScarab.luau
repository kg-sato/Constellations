--!nocheck
-- Cine/BossWays/SunScarab (docs/BOSS_REVEALS.md): dunes of black glass in an eclipse. Its sign is a half black sun with gold rays, sunk in them; its rim catches fire from both ends. 3 The fire
-- runs down into the ground, the dunes run like water, and something large and burning crosses under them, right before us. 4 We are on a hill; it breaks open along its middle, the desert slides
-- off to both sides, and under it lie black plates with fire in their seams: it is a back. 5 The hill lifts itself, sand falls from it, two horns swing up over it, and between them its ball rises like the
-- sun. Everything is slow and never stops: it moves like a tide. The desert is some hundred blocks (S.stones) that lie anew in every picture. Its home is a temple hall open to the sky. Models:
-- tools/art/boss_sets/SunScarab.py, skies: tools/boss_skies/SunScarab.py
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local LuckMath = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("LuckMath"))
local Flight = script.Parent.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local Shine = require(Flight:WaitForChild("Shine"))
local Sets = require(script.Parent.Parent:WaitForChild("Sets"))
local Stage = require(script.Parent.Parent:WaitForChild("BossStage"))

local TX = FXKit.T
local V, CF, ANG, RGB, rad, PI = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB, math.rad, math.pi
local smooth, span = Sets.Smooth, Sets.Span
local UP, WHITE = Vector3.yAxis, Color3.new(1, 1, 1)
local HIGH, INSIDE = Stage.HIGH, Stage.INSIDE

local LIGHT, RED, PALE = RGB(255, 122, 34), RGB(255, 62, 30), RGB(255, 218, 158)
local EMBER, DUST = RGB(214, 74, 22), RGB(206, 128, 82)
local GLASS = { RGB(66, 46, 68), RGB(84, 56, 74), RGB(54, 38, 60), RGB(104, 62, 66) } -- the tones of the blocks
local SIGN = V(0, -5, 0)
local STAND = V(15, 0, 36)
local SITE = V(0, 0, -88) -- where it rises
local EYES = { { 21, 25 }, { -4, 41 }, { 20, 27 }, { 0, 27 }, { 0, 29 }, { 13, 47 } } -- where the black sun stands in each picture; it is painted 24 degrees over -Z
local CELL, NX, NZ = 11, 24, 18 -- the moving blocks: how wide, how many
local BACK = INSIDE + V(0, -160, 0) -- picture 4: where its feet would be, so large that its back is a hill
local BIG = 2.4
-- its back as tools/art/beasts_boss/SunScarab.py builds it: along it (front is minus), half its width, how high
local ROWS = { { -9.2, 6, 9.6 }, { -6.4, 8.8, 12.4 }, { -3.4, 10, 14 }, { -1.4, 10, 14 }, { 2, 10.6, 15.2 }, { 6, 10.8, 15.4 }, { 10.5, 9.4, 13.6 }, { 14.4, 6.6, 10.4 }, { 17, 3.4, 7.2 } }
local DESIGN = 4.18 -- studs of the puppet a unit of those rows is

-- how high its back is over its feet, x studs from its middle and z studs behind it, at the size k; nil = beside it
local function back(x, z, k)
	local s = DESIGN * k
	local y = z / s + 1.6
	if y <= ROWS[1][1] or y >= ROWS[#ROWS][1] then
		return nil
	end
	local i = 1
	while ROWS[i + 1][1] < y do
		i += 1
	end
	local a, b = ROWS[i], ROWS[i + 1]
	local u = (y - a[1]) / (b[1] - a[1])
	local p = math.abs(x) / (s * (a[2] + (b[2] - a[2]) * u))
	if p >= 1 then
		return nil
	end
	return s * (4.1 + (a[3] + (b[3] - a[3]) * u + 0.7 - 4.1) * (1 - p ^ 2.78) ^ 0.36)
end

-- the desert when nothing is under it: long low waves that wander, a drift that has half buried the sign
local function sand(x, z, T)
	return 3.2 + 2.6 * math.sin(x / 33 + z / 52 + 0.5 * T) + 1.7 * math.sin(0.03 * x - z / 17 - 0.9 * T) + 15 * math.exp(-((x + 46) / 26) ^ 2 - ((z + 2) / 24) ^ 2)
end

-- the same once it is gone and he stands on flat ground: low before the lens
local function plain(x, z, T)
	return 0.6 + (2.6 + 2 * math.sin(x / 33 + z / 52 + 0.5 * T) + 1.4 * math.sin(0.03 * x - z / 17 - 0.9 * T)) * math.clamp((14 - z) / 40, 0.05, 1)
end

local function build(w, S, home)
	local few = S.few
	table.insert(S.out, w.Prop("SunScarabDunes", CF()))
	table.insert(S.out, w.Prop("SunScarabFloor", CF(0, -0.6, 0.02)))
	table.insert(S.out, w.Prop("SunScarabFront", CF(0, 0, 0.06)))
	for i, q in { { -330, -560, 14, 1.5 }, { 420, -620, -16, 1.8 }, { 40, -860, 4, 2.2 }, { -760, -300, 62, 1.7 }, { 800, -240, -62, 1.7 } } do
		-- (none at the height of another: where they lie over each other their tops flickered)
		table.insert(S.out, w.Prop("SunScarabFar", CF(q[1], -4 - 0.35 * i, q[2]) * ANG(0, rad(q[3]), 0), q[4]))
	end
	for _, q in { { -168, -190, 9, 1.05, 20 }, { 196, -236, -7, 1.3, -24 }, { 262, -130, 13, 0.9, -50 } } do -- needles of an old temple, half gone in the sand
		local m = w.Prop("SunScarabObelisk", CF(q[1], -8, q[2]) * ANG(0, rad(q[5]), rad(q[3])), q[4])
		Sets.Paint(Sets.Parts(m, "GlowLine"), RGB(70, 22, 14))
		table.insert(S.out, m)
	end
	local plain = Instance.new("Part") -- under it and beyond it a dark plain
	plain.Name, plain.Size, plain.CFrame, plain.Color, plain.Material = "Plain", V(2040, 1, 2040), w.Space * CF(0, -9, -500), RGB(70, 36, 40), Enum.Material.SmoothPlastic
	plain.Anchored, plain.CanCollide, plain.CanQuery, plain.CanTouch, plain.CastShadow, plain.Parent = true, false, false, false, false, w.Folder
	table.insert(S.out, plain)
	-- the ring of fire in the sign, piece by piece
	S.rim = w.Prop("SunScarabRim", CF(SIGN + V(0, 0, 0.35)), 1.012) -- round the sign, not in its faces
	S.ring = {}
	for i = 1, 15 do
		S.ring[i] = Sets.Parts(S.rim, string.format("GlowR%02d", i))
	end
	-- the blocks of the desert, each with its place in the net, its tone, its own dice
	S.stones, S.cells = {}, {}
	local wide = if few then 1.5 else 1
	S.cell = CELL * wide
	S.nx, S.nz = math.floor(NX / wide), math.floor(NZ / wide)
	local rng = Random.new(7)
	for i = 0, S.nx * S.nz - 1 do
		local p = Sets.Parts(w.Prop("SunScarabStone", CF()))[1]
		local c = GLASS[rng:NextInteger(1, #GLASS)]
		p.Size *= V(wide, 1, wide)
		p.Color = c
		S.stones[i + 1] = p
		-- (0.04 and -18.6: no two neighbours in one plane, and none in the floor's)
		S.cells[i + 1] = { x = (i % S.nx - (S.nx - 1) / 2) * S.cell + 0.04 * (i * 3 % 7), z = -18.6 + (i // S.nx - (S.nz - 1) / 2) * S.cell + 0.04 * (i % 7), c = c, r = rng:NextNumber(), hot = 0 }
	end
	S.heart = w.Prop("SunScarabHeart", CF()) -- what burns under them as it crosses
	Sets.Paint(Sets.Parts(S.heart, "GlowHeart"), RGB(190, 62, 14))
	S.glare = w.Light(60)
	S.glare.Color = LIGHT
	S.glareAt = w.Light(0).Parent
	S.glow = Shine.Halo(S.glareAt, { Color = LIGHT, Size = 70, Alpha = 0.55 })
	-- sand on its way over the ground, from the right to the left
	S.drift = {}
	for i = 1, if few then 4 else 7 do
		local z, y = 84 - 32 * i, 3 + 2 * (i % 3)
		local r = Stage.Stream(w, { Tex = Stage.SPRAY, Tile = 100 + 20 * (i % 3), Speed = 1.5 + 0.3 * (i % 4), W0 = 8 + 3 * (i % 3), W1 = 15 + 4 * (i % 3), Segments = 12, Glow = 0.2, Color = ColorSequence.new(RGB(196, 120, 84), RGB(128, 72, 64)), Fade = { 0, 1, 0.2, 0.62, 0.8, 0.7, 1, 1 } })
		r.At(V(260, y + 4, z - 40), V(90, y, z - 14), V(-90, y + 3, z + 10), V(-260, y + 8, z + 30))
		S.drift[i] = r
	end
	-- sand that falls off it as it lifts, all round its back; and off the hill, to both sides
	S.falls = {}
	for i = 1, if few then 8 else 14 do
		S.falls[i] = Stage.Stream(w, { Tex = Stage.SPRAY, Tile = 60 + 9 * (i % 4), Speed = 1.5 + 0.25 * (i % 3), W0 = 16, W1 = 28, Segments = 10, Glow = 0.4, Color = ColorSequence.new(RGB(255, 196, 126), RGB(190, 108, 74)), Fade = { 0, 0.5, 0.1, 0.05, 0.75, 0.25, 1, 1 }, Z = 5 })
	end
	S.puffs = { Stage.Splash(w, if few then 6 else 10, { Color = DUST }), Stage.Splash(w, if few then 5 else 8, { Color = DUST }) }
	S.dust = Stage.Foam(w, { Color = DUST })
	-- the fire that runs along its middle in 4, and what streams from the black sun into its ball
	S.vein = Stage.Stream(w, { Tex = Stage.STRANDS, Tile = 90, Speed = 2.6, W0 = 7, W1 = 13, Segments = 14, Glow = 0.8, Color = ColorSequence.new(RGB(255, 190, 92), LIGHT), Fade = { 0, 0.4, 0.2, 0.05, 0.8, 0.1, 1, 0.6 }, Z = 2 })
	S.feed = {}
	for i = 1, if few then 3 else 5 do
		S.feed[i] = Stage.Stream(w, { Tex = if i % 2 == 0 then Stage.STRANDS else Stage.FAR, Tile = 150, Speed = 1.6 + 0.3 * i, W0 = 60, W1 = 13, Segments = 18, Glow = 0.7, Color = ColorSequence.new(LIGHT, PALE), Fade = { 0, 1, 0.2, 0.45, 0.9, 0.15, 1, 0.5 } })
	end
	local function flames(size, rate, box)
		return w.Emitter(CF(), box, { tex = TX.flame, book = "loop", rate = rate, life = NumberRange.new(0.35, 0.7), size = FXKit.seq({ 0.5 * size, size, 0.3 * size }, 0.3 * size), alpha = FXKit.fade(0.15, 0.15, 0.5), speed = NumberRange.new(0.6 * size, 1.5 * size), light = 0.6,
			color = ColorSequence.new(RGB(255, 206, 120), RGB(255, 84, 20)) })
	end
	S.lick = { flames(5, 34, V(5, 2, 4)), flames(5, 34, V(5, 2, 4)) } -- at the two ends of the fire in the rim
	S.blaze = flames(17, 26, V(20, 16, 20)) -- round its ball
	S.sparks = w.Emitter(CF(), V(60, 6, 60), { tex = TX.ember or TX.glow, rate = 60, life = NumberRange.new(0.9, 1.9), size = FXKit.seq({ 1.6, 1, 0 }, 0.6), alpha = FXKit.fade(0, 0.05, 0.7), speed = NumberRange.new(16, 60), accel = V(-14, -16, 6), light = 1, color = ColorSequence.new(RGB(255, 214, 130), LIGHT) })
	S.glints = w.Emitter(CF(-14, 3.4, 92), V(170, 2, 150), { tex = TX.twinkle or TX.glow, book = if TX.twinkle then "loop" else nil, rate = 60, life = NumberRange.new(0.3, 0.7), size = FXKit.seq({ 0, 2.6, 0 }, 1.2), alpha = FXKit.fade(0.05, 0.2, 0.6), speed = NumberRange.new(0, 0.4), color = ColorSequence.new(PALE), light = 1 }) -- the black sun in the edges of the glass
	-- its home
	local lamp = RGB(232, 128, 40)
	Sets.Paint(Sets.Parts(home("SunScarabHall", CF(0, 0, -50)), "GlowSeam"), RGB(150, 58, 16))
	Sets.Paint(Sets.Parts(home("SunScarabDais", CF(0, 0, -74), 1.12), "GlowSun"), lamp)
	for _, side in { -1, 1 } do
		for i, z in { -10, -84, -158, -232 } do
			Sets.Paint(Sets.Parts(home("SunScarabPillar", CF(152 * side, 0, z)), "GlowBand"), lamp)
		end
		Sets.Paint(Sets.Parts(home("SunScarabBeam", CF(152 * side, 167, -121)), "GlowSun"), lamp)
		Sets.Paint(Sets.Parts(home("SunScarabPylon", CF(92 * side, 0, -290)), "GlowSlit"), RGB(214, 98, 26))
	end
	S.motes = w.Emitter(CF(HIGH + V(0, 60, -10)), V(230, 120, 190), { tex = TX.twinkle or TX.glow, book = if TX.twinkle then "loop" else nil, rate = 30, life = NumberRange.new(1.4, 2.6), size = FXKit.seq({ 0, 5, 0 }, 3), alpha = FXKit.fade(0, 0.2, 0.7),
		speed = NumberRange.new(0.5, 2.5), color = ColorSequence.new(PALE), light = 1 })
	-- its way under the desert: out behind the sign, round to the right, past before us
	w.path = Sets.Curve({ V(20, 0, -36), V(58, 0, -40), V(84, 0, -14), V(66, 0, 16), V(28, 0, 32), V(-24, 0, 36), V(-84, 0, 20) })
end

-- where the great thing under the desert is (set space) and how much of it is there
local function crossing(w, T, K)
	local u = span(T, K.dive, K.near + 0.25)
	return (w.path(0.6 * u + 0.4 * u * u)), smooth(span(T, K.dive - 0.1, K.dive + 0.5))
end

-- the fire along the middle of its back in 4: how far it has got from the front (z, set space)
local function torn(T, K)
	return -90 + 260 * span(T, K.tear, K.tear + 0.72) ^ 1.3
end

-- how high it stands in 5, 0 to 1: it lifts slowly, then more and more, and settles
local function lift(T, K)
	return smooth(span(T, K.rise - 0.12, K.strike + 0.05)) * 0.86 + 0.14 * smooth(span(T, K.rise - 0.1, K.rise + 0.5))
end

-- how far its nose still hangs down as it lifts (radians): its back comes first
local function nod(T, K)
	return rad(27 * (1 - smooth(span(T, K.rise + 0.25, K.strike + 0.1))))
end

-- every block to its place
local function desert(w, T, shot, K)
	local S = w.Set
	local on = shot ~= 7
	w.Show(S.stones, on)
	if not on then
		return
	end
	local list, cfs, space = S.stones, table.create(#S.stones), w.Space
	local at, much = nil, 0
	if shot == 3 then
		at, much = crossing(w, T, K)
	end
	local rise = if shot >= 5 then lift(T, K) else 0
	local foot = -74 + 74 * rise
	local tip = if shot >= 5 then math.sin(nod(T, K)) else 0
	local wave = if shot == 6 then T - K.roar else -1
	local cut = if shot == 4 then torn(T, K) else 0
	for i, c in S.cells do
		local x, z, y, hot, turn = c.x, c.z, 0, 0, nil
		if shot <= 3 then
			y = sand(x, z, T)
			if at then
				local dx, dz = x - at.X, z - at.Z
				local d = math.sqrt(dx * dx + dz * dz) / 40
				if d < 2.2 then
					local up = if d < 1 then 26 * (1 - d * d) ^ 0.62 else 0
					y += much * (up + 5 * math.exp(-((d - 1.22) / 0.24) ^ 2) + (if d < 1.3 then 1.4 * math.sin(34 * T + 9 * c.r) else 0))
					hot = much * math.clamp(1.15 - d, 0, 1)
					if d > 0.1 and d < 1.6 then -- they lean away from it
						local lean = 0.3 * much * math.min(d, 1.6 - d) / math.max(d * 40, 1)
						turn = ANG(dz * lean, 0, -dx * lean)
					end
				end
			end
		elseif shot == 4 then -- on its back, until the fire has got there; then to the side and down over the edge
			z = c.z + 26
			local h = back(x, z, BIG)
			local t = (cut - z) / 260 * 0.72 - math.abs(x) * 0.0016 - 0.1 * c.r
			y = (h or 0) + BACK.Y - INSIDE.Y + 7 + 2 * c.r
			if not h then
				y = -200
			elseif t > 0 then
				local side = if x < 0 then -1 else 1
				local go = 40 * t + 190 * t * t
				x += side * go
				local h2 = back(x, z, BIG)
				y = (if h2 then h2 + BACK.Y - INSIDE.Y + 6 else -160) + 26 * t - 130 * t * t
				turn = ANG(0, 0, -side * math.min(1.7 * t, 0.9))
				hot = math.clamp(1 - 2.4 * t, 0, 1)
			end
			x, y, z = x + INSIDE.X, y + INSIDE.Y, z + INSIDE.Z
		else -- the hill, and the ground round it
			z -= 44
			local ground = plain(x, z, T)
			local px, pz = x - SITE.X, SITE.Z - z -- (its front looks to us)
			local h = back(px, pz, 1)
			h = if h then h + pz * tip else nil
			y = ground
			if h and h + foot + 6 > ground then
				local far = math.sqrt(px * px + pz * pz)
				local t = T - (K.rise + 0.28 + (if pz < -6 then 0.35 else 0.62) * c.r + 0.003 * (70 - far))
				y = h + foot + 6
				if t > 0 then
					local front = pz < -6 -- (what lies on its head goes to the sides, or it would tumble down before its face)
					local out = if far > 1 then V(if front then px + (if px < 0 then -40 else 40) else px, 0, -pz * (if front then 0.5 else 1)).Unit else V(1, 0, 0)
					local go = (if front then 50 else 26) * t + 70 * t * t
					x, z = x + out.X * go, z + out.Z * go
					local h2 = back(x - SITE.X, SITE.Z - z, 1)
					y = math.max(plain(x, z, T), if h2 then h2 + (SITE.Z - z) * tip + foot + 4 else 0, y + 10 * t - 120 * t * t)
					turn = ANG(math.min(2 * t, 1.1) * out.Z, 0.6 * c.r * t, -math.min(2 * t, 1.1) * out.X)
					if y <= plain(x, z, T) + 0.1 then
						turn = nil
					end
				end
			elseif rise > 0 and rise < 1 then -- the ground beside it is torn up a little and trembles
				y += 7 * math.sin(PI * rise) * math.exp(-((math.sqrt(px * px + pz * pz) - 78) / 26) ^ 2) + 0.6 * math.sin(30 * T + 9 * c.r) * math.sin(PI * rise)
			end
			if wave > 0 then -- its roar runs through the desert
				local r = math.sqrt(px * px + pz * pz)
				y += 8 * math.exp(-((r - 40 - 190 * wave) / 20) ^ 2) * math.clamp((20 - z) / 40, 0, 1)
			end
		end
		y = if math.abs(y + 0.6) < 0.04 then -0.56 else y -- (the floor under them ends at -0.6: a slow wave left a stone lying in its plane)
		cfs[i] = space * (if turn then CF(x, y, z) * turn * CF(0, -23, 0) else CF(x, y - 23, z)) -- (a stone's own middle lies 23 under its top)
		hot = math.floor(hot * 6 + 0.5) / 6
		if hot ~= c.hot then
			c.hot = hot
			list[i].Color = c.c:Lerp(EMBER, 0.85 * hot)
		end
	end
	workspace:BulkMoveTo(list, cfs, Enum.BulkMoveMode.FireCFrameChanged)
end

local SHUT = { WingL = { -79.4, 14.6, 97.6 }, WingR = { -79.4, -14.6, -97.6 } } -- as the closed hill
local OPEN = { WingL = { 0, -16, 0 }, WingR = { 0, 16, 0 } }

return Stage.New({
	Id = "SunScarab",
	Light = LIGHT, High = RED, Pale = PALE, EyeLight = RGB(255, 196, 96), LampColor = RGB(255, 196, 150), White = RGB(255, 226, 176), Dark = RGB(40, 16, 26), DoorCloud = RGB(150, 92, 84),
	Burn = 0.86, Dim = { 0.62, 0.78 },
	Chance = "1 in " .. LuckMath.FormatOneIn(LuckMath.ShownOneIn(1, { SpeciesId = "SunScarab", SizeTier = "Normal", MutMod = "None" })),
	-- its own seconds: the fire goes into the ground; the hill tears open; its plates part; its horns swing up; its ball sets off
	Times = { near = 6.4, rise = 7.75, strike = 9.3, bolt = 9.55, roar = 10.05, gulp = 10.8, home = 11.55, word = 12.05, still = 12.9, End = 14.5, dive = 4.5, tear = 6.5, part = 7.25, horns = 8.15, ball = 8.35 },
	Dead = 0.02,
	Sign = { At = SIGN, Fire = V(0, 14, 8), Behind = V(0, 12, -46), Tint = RGB(214, 200, 206), Sleep = { RGB(52, 16, 12), RGB(52, 16, 12) }, Top = V(0, 53, 0), Spark = 24, Tips = { V(-46, 24, 4), V(-21, 38, 4), V(0, 53, 4), V(21, 38, 4), V(46, 24, 4) } },
	Stand = STAND,
	Sky = { "134190577184380", "86208780649708", "109588811442799", "114385451140853", "120608112321612", "74192881621508" }, -- Bk Dn Ft Lf Rt Up
	GreySky = { "131134252160287", "122407962611890", "71139994996844", "139320388700638", "84308400361503", "110445823804528" },
	HomeSky = { "126881633894002", "98754087858773", "127273260598306", "121691521850894", "78844664202892", "119652608546311" },
	EyeAt = function(_, shot)
		return Stage.Toward(EYES[shot][1], EYES[shot][2])
	end,
	SkyTurn = function(_, T, shot)
		local q = EYES[shot]
		return ANG(0, -rad(q[1] + 0.35 * T), 0) * ANG(rad(q[2] - 24), 0, 0)
	end,
	Suns = { { 8.6, -30, 1.4 }, { 15.4, -30, 1.3 }, { 14.6, 40, 1.5 }, { 14.6, 46, 1.5 }, { 15.2, 10, 1.8 }, { 9.4, 58, 1.8 } },
	Storm = { ClockTime = 10.6, Brightness = 1.4, ExposureCompensation = 0, FogEnd = 9000, Ambient = RGB(150, 96, 106), OutdoorAmbient = RGB(160, 100, 98), AtmosphereDensity = 0.28, AtmosphereColor = RGB(226, 132, 88), AtmosphereDecay = RGB(140, 48, 36) },
	Hall = { ClockTime = 11, Brightness = 1.9, ExposureCompensation = 0, FogEnd = 9000, Ambient = RGB(216, 164, 146), OutdoorAmbient = RGB(222, 168, 142), AtmosphereDensity = 0.12, AtmosphereColor = RGB(255, 206, 140), AtmosphereDecay = RGB(226, 130, 70) },
	Mist = RGB(204, 122, 88), MistMuch = 0.42, MistSpeed = 30,
	Grade = { Tint = RGB(255, 242, 232), Contrast = 0.17, Saturation = -0.12, Brightness = -0.04, In = 0.05 },
	HomeGrade = { Contrast = 0.06, Saturation = -0.04, In = 0.05 },
	Air = function() -- sand and embers, driven to the left
		return { tex = TX.line or TX.streak, Box = V(170, 70, 130), rate = 80, life = NumberRange.new(0.6, 1), size = FXKit.seq({ 1.6, 2.6 }, 0.6), alpha = FXKit.fade(0.45, 0.15, 0.7), speed = NumberRange.new(2, 5), accel = V(-150, 14, 40),
			orient = Enum.ParticleOrientation.VelocityParallel, light = 0.4, color = ColorSequence.new(RGB(255, 196, 140)) }
	end,
	HomeAir = function()
		return { tex = TX.glow, Box = V(150, 90, 130), rate = 30, life = NumberRange.new(3, 5), size = FXKit.seq({ 0.4, 0.6, 0.4 }, 0.3), alpha = FXKit.fade(0.15, 0.2, 0.6), speed = NumberRange.new(0.5, 2), accel = V(0.4, 1, 0), light = 0.9, color = ColorSequence.new(RGB(255, 214, 140)) }
	end,
	Build = build,
	Sounds = { bed = "BedTemple", wake = "ForgeWhoomph", light = "SandPour", voice = "VoiceBull", home = "BedTemple" },
	VoicePitch = 0.45,

	Rim = "Body", RimWide = 1.7, Head = "Head",
	Drips = { "HandL", "HandR", "Tip1", "Tip5" },
	FoamColor = DUST,
	Floaters = { Tex = TX.ember, Color = RGB(255, 190, 96), Rise = 1.8 },
	Wind = V(-70, 4, 10), ShaftMuch = 0.26, ShaftColor = RGB(255, 178, 112), Depth = { [4] = 90 },
	EyeSize = 14, MawSize = 17,
	Lens = { From = V(-20, 4, 60), To = V(-15, 5.6, 48), Sky = 26, Off = V(0, 21, 0), Mm = { 20, 17.5 } },
	Gape = 10,
	Maw = V(0, -14, -4),
	Stroke = { From = V(-60, 430, -190), To = { "Crown", "Tip1", "Tip5" } },
	Home = { At = V(0, 6, -70), Cam = { V(9, 2.6, 106), V(0, 3, 119) }, Look = { V(0, 78, -14), V(0, 91, -14) }, Him = V(-21, 0, 84), HimTurn = -14 },
	Poses = {
		rise = { Head = { 16 }, Jaw = { 0 } },
		struck = { Head = { 4 }, Jaw = { 5 } },
		roar = { Head = { -12 }, Jaw = { 24 }, ArmL = { -6 }, ArmR = { -6 } },
		gulp = { Head = { -8 }, Jaw = { 26 }, ArmL = { 8 }, ArmR = { 8 } },
		home = { Head = { 5 }, Jaw = { 15 } },
	},
	Breath = function(m)
		local b = m.breath
		return {
			Head = { 1.2 * b, 1.2 * m.tremble, 1.2 * m.tremble }, Jaw = { if m.home then 1.5 * b else 1.4 * m.tremble }, ArmL = { b, 0, 1.2 * b + 1.2 * m.tremble }, ArmR = { b, 0, -1.2 * b + 1.2 * m.tremble },
			EarL = { 0, 0, 3 * math.sin(1.1 * m.T) }, EarR = { 0, 0, -3 * math.sin(1.1 * m.T) },
		}
	end,
	Root = function(w, T, shot, K) -- its back comes first, its front lifts after it
		local u = lift(T, K)
		return CF(SITE + V(0, -74 + 74 * u + (if u >= 1 then 0 else 0.5 * math.sin(33 * T) * math.sin(PI * u)), 0)) * ANG(nod(T, K), PI - (if shot == 5 then 0 else 0.06), 0)
	end,
	Limbs = function(w, T, shot, K, turns, root, k)
		local homely = shot == 7
		-- its horns lie back over the hill and swing up; its ball comes up behind the hill like the sun and stops between them
		local up = if homely then 1 else smooth(span(T, K.horns, K.strike + 0.1))
		for _, j in { "ArmL", "ArmR" } do
			local lie = Stage.Turn({ -84 * (1 - up), (if j == "ArmL" then 14 else -14) * (1 - up), 0 })
			turns[j] = lie * (turns[j] or CFrame.identity)
		end
		local b = if homely then 1 else smooth(span(T, K.ball, K.bolt + 0.05))
		turns.Sun = CF(V(0, -86 * (1 - b) ^ 1.15, 62 * (1 - b)) * (k or 1)) * ANG(0.3 * math.sin(0.4 * T), 0.5 * T, 0)
		-- its cases and the wings under them: shut like the hill, open as it roars
		local open = if homely then 1 else smooth(span(T, K.bolt + 0.02, K.roar + 0.12))
		local beat = math.sin(2.1 * T)
		for _, side in { "L", "R" } do
			local s = if side == "L" then 1 else -1
			turns["Case" .. side] = Stage.Turn({ -14 * open, -34 * s * open, 0 })
			local shut, wide = Stage.Turn(SHUT["Wing" .. side]), Stage.Turn({ 0, (-16 + 3 * beat) * s, 2 * beat * s })
			turns["Wing" .. side] = shut:Lerp(wide, smooth(span(open, 0.15, 1)))
		end
		-- a front foot comes up and is put down before us
		if not homely then
			local step = math.sin(PI * span(T, K.strike - 0.75, K.strike - 0.1)) ^ 1.4
			turns.LegFL, turns.ShinFL = Stage.Turn({ -26 * step, 0, 0 }), Stage.Turn({ 10 * step, 0, 0 })
		end
	end,

	Shots = function(w, K)
		return {
			-- wide, low over the sand: the half sun, the black sun over it, he at its foot; close under it
			{ Cam = { V(-30, 3.4, 176), V(-20, 4.6, 134) }, Look = { V(15, 37, 0), V(12, 33, 0) }, Mm = { 21.5, 22 }, Hand = 0.14, Ease = "Out" },
			{ Cam = { V(-8, 8.4, 82), V(-6, 8.8, 72) }, Look = { V(2, 28, 0), V(1.5, 29.5, 0) }, Mm = { 18.6, 19.2 }, Roll = { -2, 0 }, Hand = 0.14 },
			-- it runs under the desert, from the sign round to us
			{ Cam = { V(-38, 12, 108), V(-30, 13, 104) }, Look = function()
				local at = crossing(w, w.now or 0, K)
				return w.Space * V(16 + 0.4 * at.X, 18, -8 + 0.3 * at.Z)
			end, Mm = { 18.5, 18 }, Roll = { 0, 4 }, Hand = 0.35, Ease = "InOut" },
			-- on the hill, along its middle to the horns
			{ Cam = { INSIDE + V(9, -3, 106), INSIDE + V(3, 2, 84) }, Look = { INSIDE + V(-4, 4, 0), INSIDE + V(0, 26, -40) }, Mm = { 17.5, 17 }, Roll = { 5, 0 }, Hand = 0.3, Ease = "InOut" },
			{ Cam = { V(-13, 4, 82), V(-10, 4.4, 70) }, Look = { V(0, 34, -80), V(0, 58, -70) }, Mm = { 19, 17.5 }, Hand = 0.45, Ease = "Out" },
		}
	end,

	Cues = function(w, K, cue, sound)
		local FX = w.FX
		local function chunks(at, n, r, speed, size, life)
			FX.Chunks({ At = w.Space * at, N = n, R = r, Dir = UP, Spread = 0.9, Speed = speed, Size = size, Life = life, G = 80, Near = 9, Colors = { RGB(60, 40, 60), RGB(92, 56, 70), RGB(150, 74, 50) } })
		end
		sound(0, "WindLoop", 0.35)
		sound(0.2, "WindHiss", 0.3, 0.7)
		sound(K.wake - 0.05, "FlameCatch", 0.5, 0.7)
		sound(K.wake + 0.5, "FireBowl", 0.4, 0.8)
		sound(K.dive, "TornadoLoop", 0.35, 0.6)
		cue(K.dive, { Sfx = "HitCrater", Opts = { Volume = 0.5, Pitch = 0.6 }, Shake = { 0.6, 1.9 } })
		sound(K.dive + 0.5, "StoneRise", 0.5, 0.5)
		cue(5.75, { Sfx = "WhooshLow", Opts = { Volume = 0.6, Pitch = 0.6 }, Shake = { 0.85, 0.7 } })
		sound(5.9, "MonsterBreath", 1.6, 0.45)
		cue(K.tear, { Sfx = "GlassCrash", Opts = { Volume = 0.35, Pitch = 0.5 }, Shake = { 0.8, 0.9 } })
		sound(K.tear + 0.05, "MoltenPour", 0.5, 0.7)
		sound(K.tear + 0.2, "SandPour", 0.6, 0.7)
		cue(K.part, { Sfx = "StoneTurn", Opts = { Volume = 0.6, Pitch = 0.5 }, Shake = { 0.6, 0.5 } })
		cue(K.rise, { Sfx = "HitBoom", Opts = { Volume = 0.6, Pitch = 0.5 }, Shake = { 0.85, 1.6 }, Do = function()
			chunks(SITE + V(0, 8, 60), 26, 50, 50, { 2, 7 }, 1.6)
		end })
		sound(K.rise + 0.05, "SandPour", 0.8, 0.6)
		sound(K.rise + 0.1, "RockDebris", 0.5, 0.5)
		sound(K.horns, "WhooshBig", 0.5, 0.5)
		sound(K.ball + 0.2, "ForgeWhoomph", 0.5, 0.5)
		cue(K.strike - 0.1, { Sfx = "HitCrater", Opts = { Volume = 0.6, Pitch = 0.7 }, Shake = { 0.85, 0.4 }, Do = function()
			chunks(V(-62, 3, -14), 14, 12, 40, { 1.5, 4.5 }, 1.1)
		end })
		sound(K.bolt + 0.05, "FireWings", 0.5, 0.6)
		cue(K.roar + 0.06, { Do = function() -- sparks and hot stones out of its mouth
			local at = w.boss.Mark("Mouth")
			FX.Chunks({ At = at, N = 34, R = 6, Dir = (w.Space * w.lens - at).Unit, Spread = 0.5, Speed = 120, Size = { 0.7, 3 }, Life = 1.1, G = 50, Near = 10, Glow = true, Cool = RGB(120, 30, 12), Colors = { LIGHT, RED, RGB(255, 190, 80) } })
		end })
	end,

	Him = function(w, T, shot, K)
		if shot == 3 then -- it goes through under him: up with it, and thrown back
			local at, much = crossing(w, T, K)
			local p = STAND + V(-7, 0, 14) * smooth(span(T, 5.0, 5.9))
			local d = (p - at).Magnitude / 40
			return CF(p.X, sand(p.X, p.Z, T) + (if d < 1 then much * 26 * (1 - d * d) ^ 0.62 else 0) + 0.4, p.Z), at + V(0, 12, 0)
		elseif shot == 4 then -- on its back, beside the tear
			local x, z = -13, 46
			local drop = 9 * span(T, K.tear + 0.4, K.tear + 0.6) ^ 2
			return CF(INSIDE + V(x, back(x, z, BIG) + BACK.Y - INSIDE.Y + 9.5 - drop, z)), INSIDE + V(0, 40, -90)
		elseif shot == 5 or shot == 6 then
			return CF(if shot == 5 then V(21, 1.2, 24) else V(22, 1, 34)), SITE + V(0, 70, 0)
		end
		return CF(STAND + UP * (sand(STAND.X, STAND.Z, T) + 0.4)), nil
	end,

	Step = function(w, T, shot, K)
		local S = w.Set
		desert(w, T, shot, K)
		if w.dimmed ~= shot and (shot == 4 or shot == 5) then -- between the walls of black glass on its back it would be too dark; after that as before (Storm, with as little colour as the stage leaves it before the stroke)
			w.dimmed = shot
			Sets.Look({ Light = if shot == 4 then { Ambient = RGB(178, 141, 140), OutdoorAmbient = RGB(182, 144, 140) } else { Ambient = RGB(122, 106, 119), OutdoorAmbient = RGB(129, 110, 119) } }, 0)
		end
		S.motes.Enabled = shot == 7
		S.glints.Enabled = shot ~= 4 and shot ~= 7
		for _, r in S.drift do
			r.x.Enabled = shot <= 3 or shot == 5 or shot == 6
		end
		-- the ring of fire: from both ends to the top; then from the top back down into the ground
		local run = 8.4 * span(T, K.wake, K.wake + 0.7)
		local gone = 8.4 * span(T, K.light + 0.05, K.dive + 0.05)
		w.Show({ S.rim }, shot <= 3)
		for i, list in S.ring do
			local from = math.min(i, 16 - i) -- 1 at the ends, 8 at the top
			local age = run - from
			local on = shot <= 3 and age > 0 and from < 8.6 - gone
			w.Show(list, on)
			if on then
				for _, p in ipairs(list) do
					p.Color = RGB(214, 84, 18):Lerp(RGB(255, 226, 150), math.clamp(1 - age / 3, 0, 1) * 0.8)
				end
			end
		end
		if shot == 3 then
			for _, p in S.signLit do
				p.Color = p.Color:Lerp(RGB(46, 14, 12), gone / 8.4)
			end
		end
		for i, e in S.lick do -- the flames at its two ends
			local u = if T < K.light then run / 8.4 else 1 - gone / 8.4
			local a = rad(-6 + 96 * u)
			e.Enabled = shot >= 2 and shot <= 3 and T > K.wake and T < K.dive + 0.1
			e.Parent.CFrame = w.Space * CF(SIGN + V((if i == 1 then -26 else 26) * math.cos(a), 26 * math.sin(a), 6))
		end
		-- what burns under the desert
		local at, much = crossing(w, T, K)
		w.Show({ S.heart }, shot == 3 and much > 0)
		if shot == 3 and much > 0 then
			S.heart:PivotTo(w.Space * CF(at + UP * (-28 + 24 * much)))
		end
		S.glare.Brightness = if shot == 3 then 1.5 * much elseif shot == 4 then 1.4 * span(T, K.tear, K.tear + 0.5) elseif shot == 5 then 1.8 * span(T, K.ball, K.bolt) elseif shot == 1 then 1.3 else 0
		if shot == 1 then
			S.glare.Parent.CFrame = w.Space * CF(-22, 16, 118)
		elseif shot == 3 then
			S.glare.Parent.CFrame, S.glareAt.CFrame = w.Space * CF(at + UP * 34), w.Space * CF(at + UP * 12)
		elseif shot == 4 then
			local z = math.min(torn(T, K), 70)
			S.glare.Parent.CFrame, S.glareAt.CFrame = w.Space * CF(INSIDE + V(0, 14, z - 16)), w.Space * CF(INSIDE + V(0, back(0, math.min(z, 150), BIG) - 160 + 4, z))
		end
		S.glow.Show(if shot == 3 then 0.55 * much elseif shot == 4 and torn(T, K) < 70 then 0.8 elseif shot == 5 or shot == 6 then 0.95 * smooth(span(T, K.ball, K.strike)) * (1 - 0.5 * span(T, K.bolt, K.roar)) else 0)
		S.glow.Size(if shot >= 5 then 150 else 70)
		-- clouds of dust: before it as it crosses, beside the tear, round the hill, at its roar
		local a, b = S.puffs[1], S.puffs[2]
		if shot == 3 then
			a.Play(T, K.dive + 0.05, V(30, 2, -38), 24, 44)
			b.Play(T, 5.62, V(22, 2, 46), 34, 36)
		elseif shot == 4 then
			a.Play(T, K.tear + 0.12, INSIDE + V(0, -12, -10), 60, 40)
			b.Play(T, K.tear + 0.5, INSIDE + V(0, -20, 40), 74, 34)
		elseif shot == 5 or shot == 6 then
			if T < K.roar then -- walls of sand, one on each side of it
				a.Play(T, K.rise + 0.05, SITE + V(-92, 0, 0), 24, 150)
				b.Play(T, K.rise + 0.4, SITE + V(92, 0, 0), 24, 150)
			else
				a.Play(T, K.roar + 0.05, SITE + V(0, 0, 14), 84, 50)
				b.Play(-9, 0, UP, 1, 1)
			end
		else
			a.Play(-9, 0, UP, 1, 1)
			b.Play(-9, 0, UP, 1, 1)
		end
		S.dust.Play(if shot == 3 then T else -99, K.dive, V(20, 7, -30), 30, 110, 2)
		-- sand that falls: off the hill as it lifts
		local pour = if shot == 5 or shot == 6 then smooth(span(T, K.rise + 0.1, K.rise + 0.5)) * (1 - smooth(span(T, K.bolt, K.roar + 0.4))) else 0
		local foot = -74 + 74 * lift(T, K)
		for i, q in S.falls do
			local u = (i - 0.5) / #S.falls
			local side = -1 + 2 * u -- from its right edge over its front to its left
			local x, z = 43 * math.sin(side * 1.45), 30 * math.cos(side * 1.45)
			local top = (back(x * 0.93, -z * 0.93, 1) or 20) - z * math.sin(nod(T, K)) + foot + 2
			q.x.Enabled = pour > 0.05 and top > 8
			if q.x.Enabled then
				local p = SITE + V(x, top, z)
				local out = V(x, 0, z).Unit
				q.At(p, p + out * 7, p + out * 13 - UP * 0.5 * top, p * V(1, 0, 1) + out * 17 + UP * 2)
				q.x.Width0, q.x.Width1 = 19 * pour, (26 + 0.2 * top) * pour
			end
		end
		-- the fire along its middle
		S.vein.x.Enabled = shot == 4 and T > K.tear
		if S.vein.x.Enabled then
			local z1 = math.min(torn(T, K), 82)
			local function on(z)
				return INSIDE + V(0, back(0, z, BIG) - 160 + 1.5, z)
			end
			local p0, p3 = on(-70), on(math.max(z1, -60))
			S.vein.At(p0, p0:Lerp(p3, 0.33) + UP * 5, p0:Lerp(p3, 0.66) + UP * 5, p3)
		end
		S.sparks.Enabled = (shot == 4 and T > K.tear or shot == 5 or shot == 6 or shot == 3 and much > 0.5)
		S.sparks.Parent.CFrame = w.Space * CF(if shot == 3 then at + UP * 16 elseif shot == 4 then INSIDE + V(0, -8, math.min(torn(T, K), 50)) else SITE + V(0, 20, 40))
	end,

	Late = function(w, T, shot, K, lens)
		local S = w.Set
		if shot == 4 then -- the hill: its back, so large that one stands on it; at the end its two cases part
			local boss = w.boss
			local open = smooth(span(T, K.part, K.rise + 0.25))
			local turns = {}
			for _, side in { "L", "R" } do
				local s = if side == "L" then 1 else -1
				turns["Case" .. side], turns["Wing" .. side] = Stage.Turn({ -9 * open, -20 * s * open, 0 }), Stage.Turn(SHUT["Wing" .. side])
			end
			local reach = smooth(span(T, K.tear + 0.25, K.rise + 0.3)) -- its horns come up before us, one on each side, and lean over us
			turns.ArmL, turns.ArmR = Stage.Turn({ -104 + 62 * reach, 14, 0 }), Stage.Turn({ -104 + 62 * reach, -14, 0 })
			boss.Only(true)
			boss.Show("Sun", false) -- (its ball comes later)
			boss.Stand(w.Space * CF(BACK), turns, BIG)
			local burn = span(T, K.tear, K.tear + 0.6)
			w.lit = { 0.1, 0.12 + 0.3 * burn, 0.12 + 0.88 * burn }
			S.lamp.Parent.Position, S.lamp.Brightness = w.Space * (INSIDE + V(-14, 26, 58)), 1.3
		end
		-- its ball burns; as it rises fire runs into it out of the black sun
		local boss = w.boss
		local ball = shot >= 5 and boss.frame.Sun and boss.frame.Sun.Position or nil
		local fire = if shot == 7 then 1 elseif shot >= 5 then span(T, K.ball + 0.2, K.bolt) else 0
		S.blaze.Enabled = ball ~= nil and fire > 0.3
		if ball then
			S.blaze.Parent.Position = ball
			if shot == 5 then
				S.glare.Parent.Position = ball + (lens - ball).Unit * 24
			end
			if shot < 7 then
				S.glareAt.Position = ball - (lens - ball).Unit * 30 -- its light in the dust behind it
			end
		end
		local stream = if shot == 5 or shot == 6 then smooth(span(T, K.strike - 0.35, K.bolt)) * (1 - smooth(span(T, K.roar, K.roar + 0.5))) else 0
		for i, q in S.feed do
			q.x.Enabled = stream > 0.03 and ball ~= nil
			if q.x.Enabled then
				local to = w.Space:PointToObjectSpace(ball)
				local eye = w.Space:PointToObjectSpace(lens)
				local from = eye + Stage.Toward(EYES[shot][1], EYES[shot][2]) * 700 + V(60 * math.sin(2.1 * i), 40 * math.cos(1.7 * i), 0)
				local side = V(math.sin(2.4 * i + T), math.cos(2.4 * i + T), 0)
				q.At(from, from:Lerp(to, 0.33) + side * 70, from:Lerp(to, 0.72) + side * 46, to)
				q.x.Width0, q.x.Width1 = 90 * stream, 16 * stream
			end
		end
	end,
})
