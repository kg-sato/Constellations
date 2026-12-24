--!strict
-- RevealWayRope (2026-12-24, docs/FILM_VARIETY.md section 2): way 4 into a pet's reveal. A thread of lightning hangs out of the cloud.
-- He takes it, pulls, it pulls back: a tug of war through hard rain, and every knock runs down the rope into his hands and jerks him
-- nearer, his heels ploughing the stones, until he hauls with both feet against the cloud. Seen from the far side of the plain: flat and
-- wide, along the rope, and on the ground at his heels.
local RevealStage = require((script.Parent :: Instance):WaitForChild("RevealStage") :: ModuleScript) :: any
local Kit = require((script.Parent :: Instance):WaitForChild("RevealWayKit") :: ModuleScript) :: any

local V, RGB, turn = Vector3.new, Color3.fromRGB, CFrame.Angles
local smooth, seg, linear, even, but, track, stage, struck = Kit.smooth, Kit.seg, Kit.linear, Kit.even, Kit.but, Kit.track, Kit.stage, Kit.struck
local WHITE = Color3.new(1, 1, 1)
local PI, RAD = math.pi, math.rad(1)

local RAIN = { ClockTime = 13, Brightness = 0.6, Ambient = RGB(66, 74, 94), OutdoorAmbient = RGB(98, 108, 132), ExposureCompensation = 0,
	AtmosphereDensity = 0.42, AtmosphereColor = RGB(150, 158, 178), AtmosphereDecay = RGB(92, 100, 124), Haze = 1.6 }

-- (hands low, at his belt: any higher and from down here they hide his face)
local PULL = but(even(V(22, 0, -34), 8, V(24, 0, 8), 30, V(6), V(-4)), { RArm = V(-34, 30, 0), RElbow = V(80) }) -- left hand forward, right at his belt
local HAUL = but(even(V(-34, 30, 0), 80, V(24, 0, 8), 30, V(12, 12, 0), V(-6, -8, 0)), { RArm = V(22, 0, -34), RElbow = V(8) }) -- and the hands change
local DIG = but(HAUL, { Waist = V(24, 14, 0), RLeg = V(40, 0, 8), LLeg = V(40, 0, -8), RKnee = V(-46), LKnee = V(-46), Neck = V(-16, -8, 0) }) -- all his weight in it
local YANKED = even(V(96, 0, -36), 0, V(30, 0, 8), 6, V(-26), V(16)) -- pulled out long
local SKI = even(V(22, 0, -34), 6, V(46, 0, 10), 44, V(4), V(-4)) -- on his heels, arms out straight, seat low
local KITE = even(V(96, 0, -36), 6, V(-18, 0, 10), 14, V(8), V(20)) -- hanging in the air behind it
local REACH = but(even(V(-44, 0, 8), 34, V(8, 0, 6), 14, V(-24), V(6)), { RArm = V(84, 0, -12), RElbow = V(20) })
local SNATCH = but(REACH, { RArm = V(48, 0, 24), RElbow = V(100), Waist = V(2, -10, 0) }) -- it bites: the hand flies back
local TAKE = but(even(V(72, 0, -36), 20, V(8, 0, 6), 14, V(-20), V(4)), { RArm = V(80, 0, -30), RElbow = V(8) })
local BACK_A = but(PULL, { RLeg = V(34, 0, 6), RKnee = V(-16), LLeg = V(-8, 0, -6), LKnee = V(-40) }) -- walking backwards with it
local BACK_B = but(PULL, { LLeg = V(34, 0, -6), LKnee = V(-16), RLeg = V(-8, 0, 6), RKnee = V(-40) })
local BRACE = but(even(V(20, 0, -36), 4, V(74, 0, 14), 56, V(-10), V(-14)), { RArm = V(-26, 40, -10), RElbow = V(70) }) -- both feet against it
local HEAVE = but(even(V(-26, 40, -10), 70, V(38, 0, 10), 8, V(8), V(-24)), { RArm = V(14, 0, -36), RElbow = V(4) }) -- and pushes off it
-- how he stands in each: leaning back in degrees, his hips' height, how far his heels are before them
local HOW: { [any]: Vector3 } = { [PULL] = V(22, 1.72, 0.85), [HAUL] = V(26, 1.66, 0.9), [DIG] = V(32, 1.4, 1.2), [YANKED] = V(-4, 1.8, 0.8), [SKI] = V(32, 1.2, 1.35), [REACH] = V(0, 2, 0),
	[SNATCH] = V(6, 2, 0), [TAKE] = V(0, 2, 0), [BACK_A] = V(14, 1.86, 0.4), [BACK_B] = V(14, 1.86, 0.4), [BRACE] = V(58, 1.7, 1.5), [HEAVE] = V(66, 1.8, 2) }

return function(K: any): any
	local env, r, n, cue, sfx, act = K.env, K.r, K.n, K.cue, K.sfx, K.act
	local short = K.short
	local H = stage(K, RAIN, 1, 0)
	local low = env.Folder:FindFirstChild("Low")
	local drift = low and low:FindFirstChildWhichIsA("ParticleEmitter") -- the set's low clouds, behind the garden
	local W: any = { Back = function()
		if drift then
			drift.Enabled = true
		end
		H.back()
	end }

	-- the line they pull along, over the open paving; x, y, z here are of that line: the cloud at 0, he at -x
	local line = turn(0, 22 * RAD, 0)
	local function at(x: number, y: number, z: number): Vector3
		return line * V(x, y, z)
	end
	-- his heels on the ground, and how he stands over them
	local heels, go = track(V(if short then -10.6 else -4.7, 0, 0))
	local stance, set = track(HOW[if short then PULL else REACH])
	local up, rise = track(Vector3.zero) -- off the ground: how high, and how much of a kite he is
	local function take(second: number, pose: any, seconds: number, wings: string?)
		act(second, pose, seconds, wings)
		set(second, HOW[pose], seconds)
	end
	-- how taut the rope is: 0 hangs through, 1 a string
	local taut, tighten = track(V(if short then 1 else 0, 0, 0))

	local function cloudAt(T: number): CFrame
		local b, since = struck(r, T)
		local pull = taut(T).X
		local x, tip = -0.5 * pull, 0.2 * pull
		if b then -- it throws itself back
			local kick = smooth(seg(since, 0, 0.06)) * math.exp(-7 * since) * (0.35 + 0.65 * b.P)
			x += 1.5 * kick
			tip -= 0.75 * kick
			tip += 0.1 * math.exp(-4 * since) * math.sin(since * 30)
		end
		local wild = smooth(seg(T, r.shakeAt, r.shakeAt + 0.3))
		tip += 0.13 * wild * math.sin(T * 29)
		return line * CFrame.new(x, 1 + 0.08 * math.sin(T * 2.2) + 0.25 * wild * math.abs(math.sin(T * 17)), 0) * turn(0, -PI / 2, 0) * turn(tip, 0.12 * wild * math.sin(T * 13), 0.1 * wild * math.sin(T * 23))
	end

	local N = if env.Phone then 10 else 18
	local blocks: { BasePart }, places: { CFrame } = {}, {}
	local stones: { any } = {}
	local function build()
		for i = 1, N + 3 + (if env.Phone then 5 else 9) do
			local p = Instance.new("Part")
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
			p.CFrame = env.AtCF(CFrame.new(0, -20, 0))
			if i <= N + 3 then -- the rope and the end behind his hands
				p.Name, p.Material, p.Size = "Rope", Enum.Material.Neon, V(0.2, 0.2, 1)
			else -- what his heels throw up
				local s = 0.16 + 0.07 * (i % 4)
				p.Name, p.Material, p.Color, p.Size = "Stone", Enum.Material.SmoothPlastic, if i % 2 == 0 then RGB(134, 136, 160) else RGB(150, 134, 128), V(s * 1.3, s, s)
				table.insert(stones, { p = p, at = -9, i = i })
			end
			p.Parent = env.Folder
			table.insert(H.parts, p)
			blocks[i], places[i] = p, p.CFrame
		end
	end

	local last: CFrame? = nil -- his root a frame ago: his hand is read from there and carried along
	local grip = V(-5, 2.8, 0)
	local seen, was, changed = r.color, r.color, -9
	local dusty = 0
	local function rope(T: number, root: CFrame)
		local hand = if last then root * last:PointToObjectSpace(env.Space:PointToObjectSpace(env.Avatar.Hand())) else root * V(1, 2.8, -1.6)
		local both = root:PointToObjectSpace(hand)
		local held, won = if short then 1 else smooth(seg(T, 1.56, 1.66)), if short then 1 else smooth(seg(T, 2, 3))
		grip = root * V(both.X * (1 - (if short then 1 else smooth(seg(T, 1.9, 2.2)))), both.Y, both.Z - 0.1)
		if r.color ~= seen then
			was, seen, changed = seen, r.color, T
		end
		local loose = at(-2.4 + 0.22 * math.sin(T * 3.1), 2.1 + 0.18 * math.sin(T * 4.7), 0.25 * math.sin(T * 2.3))
		local a, b = env.Cloud.Core() + at(-0.35, 0, 0), loose:Lerp(grip, held)
		local pull = taut(T).X
		local sag = (1 - pull) * (0.5 + 1.1 * held)
		local jag = 0.13 + 0.2 * (1 - pull) + 0.3 * r.flash
		local roll = math.floor(T * 24)
		local front = (T - changed) / 0.11 -- the colour of a knock runs along it into his hands
		local function node(i: number): Vector3
			local u = i / N
			local p = a:Lerp(b, u) - V(0, 4 * sag * u * (1 - u), 0)
			if u > 1 then -- the end behind his hands whips about
				local w = i - N
				p = b + at(-0.55 * w, -0.32 * w * w + 0.3 * math.sin(T * 13 - w), 0.35 * w * math.sin(T * 9 + w)) * won
			end
			local k = if i == 0 or i == N then 0 else jag
			return p + V(0, 2 * k * math.noise(i * 1.7, roll * 0.73, 1.3), 2 * k * math.noise(i * 1.7, roll * 0.73, 7.9))
		end
		local from = node(0)
		for i = 1, N + 3 do
			local to = node(i)
			local len = math.max((to - from).Magnitude, 0.02)
			local swell = math.max(0, 1 - 6 * math.abs(i / N - front)) -- the knock itself, on its way
			local w = (if i > N then 0.13 else 0.17) + 0.1 * r.flash + 0.3 * swell
			local p = blocks[i]
			p.Size = V(w, w, len + 0.6 * w)
			p.Color = (if i / N <= front then seen else was):Lerp(WHITE, 0.3 + 0.4 * swell)
			places[i] = env.AtCF(CFrame.lookAt((from + to) / 2, to, if math.abs((to - from).Unit.Y) > 0.98 then V(1, 0, 0) else V(0, 1, 0)))
			from = to
		end
	end

	function W.Move(T: number, dt: number)
		if #blocks == 0 then
			build()
		end
		env.Cloud.At(cloudAt(T))
		local foot, how, air = heels(T), stance(T), up(T)
		local hips = foot + V(-how.Z, how.Y, 0)
		local rot = turn(0, -PI / 2, 0) * turn(how.X * RAD, 0, 0)
		if air.Y > 0 then
			hips = hips:Lerp(V(foot.X, 0, 0) + V(0.25 * math.sin(T * 5), air.X + 0.35 * math.sin(T * 7), 0.9 * math.sin(T * 2.3)), air.Y)
			rot = rot:Lerp(turn(0, -PI / 2, 0) * turn(-42 * RAD, 0, 0.16 * math.sin(T * 2.3)), air.Y)
		end
		hips, rot = line * hips, line * rot
		H.body(hips, rot)
		local root = CFrame.new(hips) * rot * CFrame.new(0, -2, 0)
		rope(T, root)
		last = root
		r.lampAt = if taut(T).X > 0.5 then grip + at(0.7, 0.7, -1.5) else at(-2.2, 3, -2)
		-- his heels plough
		local speed = (heels(T + 0.02).X - heels(T - 0.02).X) / 0.04
		if air.Y == 0 and speed > 2.5 then
			for _, e in stones do
				if T - e.at > 0.5 and (T * 60 + e.i * 7) % 9 < 3 then
					e.at, e.from, e.v = T, line * (foot + V(0.1, 0.1, 0.5 * (e.i % 3 - 1))), at(2 + 0.25 * speed + e.i % 3, 4 + e.i * 1.7 % 4, 2.6 * (e.i % 5 - 2))
					break
				end
			end
			if T - dusty > 0.07 then
				dusty = T
				RevealStage.Dust(env.At(line * (foot + V(0.3, 0.2, 0))), RGB(186, 190, 206), 2, 0.9 + 0.05 * speed, 0.45)
			end
		end
		for _, e in stones do
			local s = T - e.at
			if s < 0.7 and e.from then
				places[e.i] = env.AtCF(CFrame.new(e.from + e.v * s - V(0, 14 * s * s, 0)) * turn(s * 9, e.i, s * 7))
			else
				places[e.i] = env.AtCF(CFrame.new(0, -20, 0))
			end
		end
		workspace:BulkMoveTo(blocks, places, Enum.BulkMoveMode.FireCFrameChanged)
	end

	-- a point beside his heels, wherever he is by now
	local function by(x: number, y: number, z: number): () -> Vector3
		return function()
			return env.At(line * (heels(r.clock or 0) + V(x, y, z)))
		end
	end
	local function face(): Vector3
		return K.head() - V(0, 0.35, 0)
	end
	local function shot(o: any)
		table.insert(K.shots, o)
	end

	local x = if short then -10.6 else -12.4 -- where his heels are after all that was
	function W.Hit(second: number, k: number, quick: boolean?)
		local p = K.power(k)
		local far = if short then 5.4 / n else if quick then 1 else if k == 4 then 4.6 else 1.3 + 1.5 * p
		if not short and (k == 5 or k == 6) then -- in the air: it snaps the kite down and up again
			rise(second + 0.03, V(if k == 5 then 5 else 6.5, 1, 0), 0.12)
			rise(second + 0.2, V(if k == 5 then 9.5 else 11, 1, 0), 0.5)
			act(second + 0.02, YANKED, 0.08, "open")
			act(second + 0.3, KITE, 0.3, "beat")
			sfx(second + 0.04, "WhooshBig", 0.3 + 0.3 * p, 1.1)
			return
		end
		x = math.min(x + far, -3.6)
		local skid = if short or quick then 0.2 elseif k == 4 then 0.8 else 0.24 + 0.12 * p
		take(second + 0.02, if k >= 4 and not quick or k == n then SKI else YANKED, 0.07, if k >= 3 then "open" else nil)
		go(second + 0.03, V(x, 0, 0), skid, 0, function(u: number): number
			return 1 - (1 - u) ^ 2.2
		end)
		sfx(second + 0.03, "WhooshFast", 0.2 + 0.4 * p, 1.15 - 0.2 * p)
		sfx(second + 0.05, "RockDebris", 0.16 + 0.3 * p, 1.25)
		if not quick and k ~= 4 then -- and he digs in again
			take(second + 0.42, if k % 2 == 1 then HAUL else PULL, 0.22, "fold")
			x -= 0.5
			go(second + 0.5, V(x, 0, 0), 0.3)
			sfx(second + 0.5, "ClothRush", 0.3, 1.1)
		elseif quick or short then
			take(second + skid + 0.01, if k % 2 == 1 then HAUL else PULL, 0.1)
		end
	end

	local function heave(second: number, pose: any, seconds: number) -- one pull, hand over hand
		take(second, pose, seconds)
		sfx(second, "ClothRush", 0.32, 1.05)
	end

	function W.Open(): number
		sfx(0, "BedStorm", 0.9)
		sfx(0, "RainLoop", 1.3)
		sfx(0, "CueForge", 0.9, 1, { Land = 12, FadeIn = 0.8 })
		cue(0.5, { Do = function() -- a crack, and there it hangs
			env.Veil(0)
			r.flash = 0.7
			env.Cloud.Bolts()
		end })
		sfx(0.5, "CloudCrackle", 0.6, 1.2)
		sfx(0.5, "BoltHold", 0.3, 1.25, { For = 1.7 })
		-- close: the thread, and a hand that would like to
		shot({ At = 0, Mm = { 32, 36 }, Hand = 0.2, Soft = 0.2, Cam = { at(-2.8, 3, -10), at(-3.1, 2.9, -8.9) }, Look = { at(-2.8, 3.4, 0), at(-3, 3.6, 0) },
			Grade = { Tint = RGB(236, 242, 255), Contrast = 0.14, Saturation = -0.14, In = 0.05 } })
		take(0, but(REACH, { RArm = V(60, 0, 0), RElbow = V(60) }), 0.01)
		set(0, HOW[REACH], 0.01)
		take(0.72, REACH, 0.34)
		cue(1.1, { Do = function() -- it bites
			RevealStage.Bolt(env.At(grip), env.At(at(-2.4, 2.1, 0)), WHITE, 0.3)
			r.flash = math.max(r.flash, 0.45)
			env.Face("wince")
		end })
		sfx(1.1, "CloudCrackle", 0.7, 1.5)
		take(1.12, SNATCH, 0.07)
		take(1.42, TAKE, 0.16)
		cue(1.6, { Do = function()
			r.flash = math.max(r.flash, 0.5)
			env.Cloud.Bolts()
			env.Face("calm")
		end })
		sfx(1.6, "ZapDash", 0.4, 1.1)
		-- flat, from far off: he walks away with it until there is no more
		shot({ At = 2.1, Mm = { 46, 50 }, Hand = 0.15, Cam = { at(-6.6, 3, -25), at(-7, 2.8, -23.4) }, Look = { at(-6.4, 3, 0), at(-6.9, 2.9, 0) } })
		for i = 0, 5 do
			take(1.92 + 0.19 * i, if i % 2 == 0 then BACK_A else BACK_B, 0.17)
			sfx(2.02 + 0.19 * i, "LaunchThump", 0.13, 1.9)
		end
		go(1.92, V(-12.2, 0, 0), 1.2, 0, function(u: number): number
			return u ^ 1.25
		end)
		tighten(2.6, V(0.45, 0, 0), 0.5)
		tighten(3.1, V(1, 0, 0), 0.05)
		take(3.12, YANKED, 0.06)
		go(3.12, V(-11.5, 0, 0), 0.12)
		cue(3.12, { Shake = { 0.35, 0.18 }, Do = function() -- twang
			r.flash = math.max(r.flash, 0.55)
			env.Cloud.Knock(0.5, 1)
			env.Face("awe")
			env.Mark("shock")
		end })
		sfx(3.12, "BoltStrike", 0.45, 1.3)
		sfx(3.12, "ChainRattle", 0.3, 1.3)
		take(3.3, HAUL, 0.2)
		go(3.34, V(-12.1, 0, 0), 0.4)
		-- on the ground at his heels: he means it
		shot({ At = 3.5, Mm = 32, Hand = 0.35, Cam = { by(4.6, 0.42, -4.6), by(4.1, 0.38, -4.1) }, Look = { by(-0.4, 2.4, 0), by(-0.5, 2.6, 0) } })
		cue(3.5, { Do = function()
			env.Face("wince")
		end })
		heave(3.6, DIG, 0.16)
		take(3.82, HAUL, 0.12)
		heave(3.98, DIG, 0.18)
		go(3.86, V(-12.4, 0, 0), 0.3)
		return 4.3
	end
	-- where his heels are as each of these begins (nil: where he is)
	local FROM: { any } = { nil, nil, nil, -12, -10.4, nil }
	local SHOTS: { any } = {
		-- along the rope, into his face
		{ Mm = { 50, 58 }, Hand = 0.3, Soft = 0.2, Cam = { at(-1.9, 6.1, -3.6), at(-2.7, 5.9, -3.3) }, Look = face },
		-- flat again and nearer: him alone, and what pulls at him is out of the picture
		{ Mm = { 60, 66 }, Hand = 0.2, Soft = 0.15, Cam = { at(-9.6, 1.6, -21), at(-9.2, 1.5, -19.6) }, Look = { at(-10.6, 3, 0), at(-9.4, 3, 0) } },
		-- past what he pulls at, from behind it
		{ Mm = { 27, 30 }, Hand = 0.35, Cam = { at(3.4, 3.8, -4.7), at(2.8, 3.4, -4.3) }, Look = by(1.4, 2.4, 1) },
		-- before him, over the stones: he skis
		{ Mm = 28, Hand = 0.5, Roll = { 3, -4 }, Cam = { by(3.6, 1.3, -6.8), by(3, 1, -5.9) }, Look = by(0, 2.7, 0) },
		-- up with him: a kite on a line
		{ Mm = 25, Hand = 0.25, Cam = { at(-5, 1.2, -13), at(-6.4, 3.4, -15), at(-7, 6.5, -16) }, Look = function(): Vector3
			return K.head():Lerp(K.core(), 0.3)
		end },
		-- through the gate, from outside the garden
		{ Mm = { 36, 40 }, Hand = 0.1, Cam = { V(-10.6, 3.4, -100), V(-10.2, 3.2, -90) }, Look = { V(-8, 8, 0), V(-7.8, 7.6, 0) } },
	}
	function W.Shot(k: number, t: number)
		local o = table.clone(SHOTS[k])
		o.At = t
		shot(o)
		local hit = t + K.HIT[k]
		if FROM[k] then
			x = FROM[k]
			go(t, V(x, 0, 0), 0)
		end
		if k <= 4 then
			heave(t + 0.06, if k % 2 == 1 then HAUL else PULL, 0.18)
			cue(hit + 0.02, { Do = function()
				env.Face("awe")
			end })
			cue(hit + 0.5, { Do = function()
				env.Face("wince")
			end })
		elseif k == 5 then -- then from the air
			rise(t, V(2.4, 1, 0), 0.01)
			rise(t + 0.02, V(7, 1, 0), 0.46)
			act(t, KITE, 0.01, "beat")
			sfx(t + 0.05, "WingFlapBig", 0.7)
			sfx(t + 0.34, "WingFlapBig", 0.6, 1.08)
			cue(t + 0.05, { Do = function()
				env.Face("laugh")
			end })
		else
			rise(t, V(8.5, 1, 0), 0)
			act(t, KITE, 0.01, "beat")
			cue(t, { Do = function() -- they would drift right before this lens
				if drift then
					drift.Enabled = false
					drift:Clear()
				end
			end })
		end
	end
	function W.Fast(t: number)
		shot({ At = t, Mm = { 37, 42 }, Hand = 0.3, Cam = { at(-6.6, 1.9, -20), at(-6, 1.8, -18) }, Look = { at(-6.6, 3, 0), at(-5.8, 3, 0) } })
	end
	local function ground(t: number, at: number)
		x = at
		go(t, V(x, 0, 0), 0)
		rise(t, Vector3.zero, 0)
	end
	function W.Dark(t: number, hardest: number) -- every colour comes down the rope into his hands
		ground(t, -9.4)
		take(t, PULL, 0.01, "fold")
		shot({ At = t, Mm = { 60, 78 }, Hand = 0.3, Soft = 0.15, Cam = { by(5.4, 2.5, -4.6), by(4.8, 2.7, -4) }, Look = function(): Vector3
			return K.head():Lerp(env.At(grip), 0.42)
		end })
		cue(t, { Do = function()
			env.Face("wince")
			env.Mark("sweat")
		end })
		for i = 0, math.floor((hardest - 0.3 - t) / 0.36) do
			heave(t + 0.1 + 0.36 * i, if i % 2 == 0 then HAUL else PULL, 0.18)
		end
	end
	function W.Shake(t: number, len: number) -- it reels him in; both feet against it he hauls on
		if n >= 5 then
			ground(t, -8.4)
		end
		take(t, SKI, 0.08, "open")
		go(t, V(-2.5, 0, 0), 0.42 * len, 0, function(u: number): number
			return u ^ 1.5
		end)
		sfx(t, "RockDebris", 0.4, 1.15)
		local there = t + 0.42 * len
		take(there - 0.04, BRACE, 0.1)
		sfx(there, "CloudHit", 0.5, 1.1)
		cue(there, { Shake = { 0.4, 0.2 }, Do = function()
			env.Cloud.Knock(0.6, 1)
			env.Face("wince")
		end })
		for i = 0, math.floor((0.58 * len - 0.24) / 0.2) do
			heave(there + 0.12 + 0.2 * i, if i % 2 == 0 then HEAVE else BRACE, 0.15)
		end
		shot({ At = t, Mm = { 34, 44 }, Ease = "In", Hand = 0.45, Roll = { 0, 5 }, Cam = { at(-5, 2.6, -14.4), at(-3.4, 2.4, -10.8) }, Look = { at(-5.2, 2.6, 0), at(-3.3, 2.8, 0) } })
	end
	function W.Short(): (number) -> ()
		shot({ At = 0, Mm = { 36, 40 }, Hand = 0.3, Cam = { at(-5.8, 3, -16.6), at(-5.4, 2.8, -14.6) }, Look = { at(-6.3, 2.6, 0), at(-5.6, 2.6, 0) },
			Grade = { Tint = RGB(236, 242, 255), Contrast = 0.14, Saturation = -0.14 } })
		sfx(0, "BedStorm", 0.9)
		sfx(0, "RainLoop", 1.3)
		take(0, PULL, 0.01)
		cue(0.1, { Do = function()
			env.Face("wince")
		end })
		heave(0.2, HAUL, 0.16)
		heave(0.44, PULL, 0.16)
		return function(at4: number)
			shot({ At = at4, Mm = { 32, 36 }, Hand = 0.5, Cam = { at(-4.4, 4.4, -10), at(-3.8, 4.2, -8.8) }, Look = by(0.6, 2.2, 0) })
		end
	end
	return W
end
