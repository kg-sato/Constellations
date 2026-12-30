--!strict
-- RevealWayRope (2026-12-24, docs/FILM_VARIETY.md section 2): way 4 into a pet's reveal. A thread of lightning hangs out of the cloud.
-- He takes it, pulls, it pulls back: a tug of war through hard rain, and every knock runs down the rope into his hands and jerks him
-- nearer, his heels ploughing the stones, until he hauls with both feet against the cloud. Seen from the far side of the plain: flat and
-- wide, along the rope, and on the ground at his heels.
-- 2026-12-29 (owner: "the lightning / string you pull on in the cutscenes still needs a little work"): it was one flat white strip of even kinks,
-- held by one hand, with a stick for an end. Now it is a cord of lightning: a white-hot core in a sheath of the knock's colour, which strikes
-- anew eleven times a second, fine arcs and a glow along all of it, forks that leap off, sparks where it leaves the cloud and where he holds
-- it; it runs through both his hands and its end whips about beside him, thinner and thinner. (Later that night, two reviewers: its side branches
-- were bars with a square cut, its end a stick. All of it is Beams now: every end thins to a point and fades, the tail curls like a whip.)
local RevealStage = require((script.Parent :: Instance):WaitForChild("RevealStage") :: ModuleScript) :: any
local Kit = require((script.Parent :: Instance):WaitForChild("RevealWayKit") :: ModuleScript) :: any
local FXKit = require(((script.Parent :: Instance).Parent :: Instance):WaitForChild("Flight"):WaitForChild("FXKit") :: ModuleScript) :: any
local Shine = require(((script.Parent :: Instance).Parent :: Instance):WaitForChild("Flight"):WaitForChild("Shine") :: ModuleScript) :: any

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

	-- the cord: N links at most from the cloud to his front hand (as many as its length asks for), two between his hands, TAIL behind them; every
	-- link has a core and a sheath. FORKS leap off it (three links and a twig of two), ARCS jump along it from one bend to another
	local N, TAIL, FORKS, ARCS = if env.Phone then 13 else 22, if env.Phone then 7 else 10, if env.Phone then 2 else 4, if env.Phone then 1 else 3
	local FORK, ARC = 5, 4 -- links of one
	local AWAY = CFrame.new(0, -20, 0)
	local ELECTRIC = RGB(96, 176, 255) -- while no knock has a colour yet
	local blocks: { BasePart }, places: { CFrame } = {}, {}
	local stones: { any } = {}
	local ends: { Attachment }, sparks: { ParticleEmitter } = {}, {}
	local links: { { Core: Beam, Sheath: Beam?, A: Attachment, B: Attachment, Color: Color3? } } = {}
	local glow: Beam? = nil
	local knots: { { i: number, halo: any } } = {} -- a small knot of light at each fist: the cord goes in there, it is not cut off on the hand
	local function build()
		local function piece(name: string, material: Enum.Material, size: Vector3): BasePart
			local p = Instance.new("Part")
			p.Name, p.Material, p.Size, p.CFrame = name, material, size, env.AtCF(AWAY)
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
			p.Parent = env.Folder
			table.insert(H.parts, p)
			return p
		end
		local function moves(p: BasePart): number
			table.insert(blocks, p)
			places[#blocks] = p.CFrame
			return #blocks
		end
		for i = 1, if env.Phone then 5 else 9 do -- what his heels throw up
			local s = 0.16 + 0.07 * (i % 4)
			local p = piece("Stone", Enum.Material.SmoothPlastic, V(s * 1.3, s, s))
			p.Color = if i % 2 == 0 then RGB(134, 136, 160) else RGB(150, 134, 128)
			table.insert(stones, { p = p, at = -9, i = moves(p) })
		end
		for k = 1, 2 do
			local p = piece("RopeKnot", Enum.Material.SmoothPlastic, V(0.17, 0.17, 0.17))
			p.Transparency = 1 -- (its halo is all of it: as a ball it was a hard white dot)
			knots[k] = { i = moves(p), halo = Shine.Halo(p, { Color = ELECTRIC, Size = 1.7, Alpha = 0.85, Star = true }) }
		end
		-- its links, a glow from end to end, sparks at both
		local hold = piece("RopeLight", Enum.Material.SmoothPlastic, V(0.2, 0.2, 0.2))
		hold.Transparency, hold.CFrame = 1, env.AtCF(CFrame.new(-6, 2, 0))
		local function spot(): Attachment
			local e = Instance.new("Attachment")
			e.Parent = hold
			return e
		end
		local function beam(a: Attachment, b: Attachment, texture: string?, segments: number, clear0: number, clear1: number): Beam
			local x = Instance.new("Beam")
			x.Texture, x.TextureMode, x.TextureLength, x.TextureSpeed = texture or "", Enum.TextureMode.Stretch, 1, 0
			x.LightEmission, x.LightInfluence, x.FaceCamera, x.Segments = 1, 0, true, segments
			x.Transparency = NumberSequence.new(clear0, clear1)
			x.Attachment0, x.Attachment1, x.Parent = a, b, hold
			return x
		end
		-- clear0, clear1 = how much of it has faded away at its two ends
		local function link(clear0: number, clear1: number, sheath: boolean)
			local a, b = spot(), spot()
			table.insert(links, { A = a, B = b, Core = beam(a, b, FXKit.tex("aura_ray") or FXKit.T.beamSoft, 1, clear0, clear1),
				Sheath = if sheath then beam(a, b, FXKit.T.beamSoft, 1, 1 - 0.8 * (1 - clear0), 1 - 0.8 * (1 - clear1)) else nil })
		end
		for _ = 1, N + 2 do
			link(0, 0, true)
		end
		for i = 1, TAIL do
			link(((i - 1) / TAIL) ^ 1.8, (i / TAIL) ^ 1.8, true)
		end
		for _ = 1, FORKS do
			link(0, 0.1, true)
			link(0.1, 0.35, true)
			link(0.35, 1, true)
			link(0.2, 0.4, true) -- the twig
			link(0.4, 1, true)
		end
		for _ = 1, ARCS do
			for i = 1, ARC do
				link(if i == 1 then 0.8 else 0.25, if i == ARC then 0.8 else 0.25, false)
			end
		end
		ends[1], ends[2] = spot(), spot()
		local g = beam(ends[1], ends[2], FXKit.T.glow, if env.Phone then 8 else 14, 0.45, 0.45)
		g.Width0, g.Width1 = 3.4, 3.4
		glow = g
		for i = 1, 2 do -- at the cloud, at his hands
			local e = Instance.new("ParticleEmitter")
			e.Texture, e.LightEmission, e.LightInfluence = FXKit.T.spark or FXKit.T.star4 or "", 1, 0
			e.Rate, e.Lifetime, e.Speed = if env.Phone then 9 else 20, NumberRange.new(0.16, 0.4), NumberRange.new(3, 9)
			e.SpreadAngle, e.Acceleration, e.Drag = Vector2.new(180, 180), V(0, -16, 0), 2
			e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.34), NumberSequenceKeypoint.new(1, 0) })
			e.Parent = ends[i]
			sparks[i] = e
		end
	end

	local last: CFrame? = nil -- his root a frame ago: his hands are read from there and carried along
	local grip = V(-5, 2.8, 0)
	local seen, was, changed = r.color, r.color, -9
	local dusty = 0
	local function hash(a: number, b: number): number -- the same number for the same two, -1 to 1
		return 2 * ((math.sin(a * 12.9898 + b * 78.233) * 43758.5453) % 1) - 1
	end
	local function vivid(c: Color3): Color3 -- a colour that glows: a grey one is lightning's own blue
		local h, sat, v = c:ToHSV()
		return if sat < 0.18 then ELECTRIC else Color3.fromHSV(h, math.max(sat, 0.62), math.max(v, 0.95))
	end
	local function rope(T: number, root: CFrame)
		local function hand(left: boolean): Vector3
			return if last then root * last:PointToObjectSpace(env.Space:PointToObjectSpace(env.Avatar.Hand(left))) else root * V(if left then -1 else 1, 2.8, -1.6)
		end
		local held, won = if short then 1 else smooth(seg(T, 1.56, 1.66)), if short then 1 else smooth(seg(T, 1.9, 2.4))
		local one, two = hand(false), hand(true)
		if won > 0 and (two - one):Dot(line.RightVector) > 0 then -- the hand nearer to the cloud has it first
			one, two = two, one
		end
		grip = one
		if r.color ~= seen then
			was, seen, changed = seen, r.color, T
			if sparks[2] and held > 0.5 then
				sparks[2]:Emit(if env.Phone then 5 else 14)
			end
		end
		local loose = at(-2.9 + 0.3 * math.sin(T * 3.1), 1.9 + 0.3 * math.sin(T * 4.7), -0.5 + 0.35 * math.sin(T * 2.3))
		local a, b = env.Cloud.Core() + at(-0.35, 0, 0), loose:Lerp(grip, held)
		local pull, bright = taut(T).X, math.min(r.flash, 1)
		local sag = (1 - pull) * (0.35 + 1.1 * held)
		local span = b - a
		local long = math.max(span.Magnitude, 0.1)
		local n = math.clamp(math.ceil(long / 0.55), 5, N)
		local flip = math.floor(T * 11) -- it strikes anew: a new shape, held for a moment
		local age = T - changed
		local front = age / 0.15 -- a knock runs along it into his hands
		local ring = pull * math.exp(-5 * age) * math.sin(age * 52) * 0.42 -- and it hums like a string after it
		local kink = math.min(0.09 * long, 0.2 + 0.16 * (1 - pull) + 0.2 * bright)
		local up = span.Unit:Cross(at(0, 0, 1))
		up = if up.Magnitude > 0.05 then up.Unit else V(0, 1, 0)
		local side = span.Unit:Cross(up)
		local function pulse(u: number): number
			return math.exp(-((u - front) * 5) ^ 2)
		end
		local function wander(x: number, seed: number): number -- a slow swing under the sharp bends: a row of even teeth is a saw, not lightning
			local i = math.floor(x)
			return hash(i, seed) + (hash(i + 1, seed) - hash(i, seed)) * smooth(x - i)
		end
		local function node(i: number): Vector3
			local u = i / n
			if i > 0 and i < n then
				u += 0.36 * hash(i, flip) / n
			end
			local p = a:Lerp(b, u) + V(0, ring * math.sin(math.pi * u) - 4 * sag * u * (1 - u), 0)
			if i == 0 or i == n then
				return p
			end
			local k = kink * (1.15 * wander(i / 3, flip + 0.5) + 0.75 * hash(i, flip + 0.5)) * (1 + 0.8 * pulse(u))
			p += up * k + side * (0.7 * kink * hash(i + 40, flip))
			return V(p.X, math.max(p.Y, 0.18), p.Z)
		end
		local new, old = vivid(seen), vivid(was)
		local lens = (workspace.CurrentCamera :: Camera).CFrame.Position
		-- one link: its core white-hot, its sheath in the colour; thin0, thin1 = how much of its full width at its two ends
		local function draw(i: number, from: Vector3, to: Vector3, thin0: number, thin1: number, u: number)
			local l = links[i]
			local on = (to - from).Magnitude > 0.02 and thin0 + thin1 > 0.02
			l.Core.Enabled = on
			if l.Sheath then
				l.Sheath.Enabled = on
			end
			if not on then
				return
			end
			local wa, wb = env.At(from), env.At(to)
			l.A.WorldPosition, l.B.WorldPosition = wa, wb
			local full = 0.12 + 0.04 * bright + 0.06 * pulse(u)
			local w0 = thin0 * full * math.clamp((lens - wa).Magnitude / 9, 0.3, 1) -- thinner close to the lens: its bends stay to be seen
			local w1 = thin1 * full * math.clamp((lens - wb).Magnitude / 9, 0.3, 1)
			l.Core.Width0, l.Core.Width1 = 2.4 * w0, 2.4 * w1
			local color = if u <= front then new else old
			if l.Color ~= color then
				l.Color = color
				l.Core.Color = ColorSequence.new(color:Lerp(WHITE, if l.Sheath then 0.86 else 0.5))
				if l.Sheath then
					l.Sheath.Color = ColorSequence.new(color)
				end
			end
			if l.Sheath then
				l.Sheath.Width0, l.Sheath.Width1 = 7 * w0, 7 * w1
			end
		end
		local nodes = { [0] = node(0) }
		local function thick(i: number): number -- free it ends in a point; held it narrows into the fist
			return if held < 0.5 then 1.1 * (1 - i / n) else 1.25 - 0.6 * i / n
		end
		for i = 1, N do
			if i <= n then
				nodes[i] = node(i)
				draw(i, nodes[i - 1], nodes[i], thick(i - 1), thick(i), i / n)
			else
				draw(i, b, b, 0, 0, 1)
			end
		end
		-- through his other hand, and the end whips about on the lens's side of him
		local rear = b:Lerp(two, won)
		local bend = b:Lerp(rear, 0.5 + 0.2 * hash(3, flip)) + (up * (if flip % 2 == 0 then 0.16 else -0.16) + side * (0.1 * hash(4, flip))) * won
		draw(N + 1, b, bend, 0.65 * won, 0.65 * won, 1)
		draw(N + 2, bend, rear, 0.65 * won, 0.65 * won, 1)
		for k, knot in knots do
			local p, on = if k == 1 then b else rear, if k == 1 then held else won
			local toLens = env.Space:PointToObjectSpace(lens) - p
			places[knot.i] = env.AtCF(if on > 0.5 then CFrame.new(p + toLens.Unit * 0.62) else AWAY)
			knot.halo.Color(new)
			knot.halo.Show(on * (0.75 + 0.25 * hash(k, flip)))
		end
		-- the tail: it hangs down behind his fists, whips, and rolls up tighter towards its end
		local from, bow = rear, -1 + 0.4 * math.sin(T * 4.3)
		for i = 1, TAIL do
			bow += (0.62 * i / TAIL + 0.34 * math.sin(T * 9 - 7 * i / TAIL)) * 10 / TAIL
			local way = at(-math.cos(bow), math.sin(bow), -0.4 - 0.25 * math.sin(T * 5 - i))
			local to = from + (way.Unit * (3.3 / TAIL) + (up * hash(i, flip) + side * hash(i + 9, flip)) * 0.07) * won
			to = V(to.X, math.max(to.Y, 0.15), to.Z)
			draw(N + 2 + i, from, to, 0.62 * won * (1 - (i - 1) / TAIL), 0.62 * won * (1 - i / TAIL), 1)
			from = to
		end
		-- forks: each bends twice, has a twig, and goes out again before the next stroke
		local along, burn = span.Unit, 1 - 0.75 * (T * 11 - flip)
		local first = N + 2 + TAIL
		for f = 1, FORKS do
			local k = math.clamp(1 + math.floor((0.5 + 0.5 * hash(f, flip + 9)) * 0.85 * (n - 1)), 1, n - 1) -- (none before his chest)
			local p0 = nodes[k]
			local w = if hash(f + 20, flip) > -0.35 and long > 2 then 0.6 * burn else 0
			local function off(j: number): Vector3
				return up * hash(f + 5 * j, flip + 6) + side * hash(f + 7 * j, flip + 2)
			end
			local way = (up * (if hash(f, flip + 3) > 0 then 1 else -1) + side * (0.8 * hash(f + 5, flip)) + along * (0.5 + 0.5 * hash(f + 7, flip))).Unit
			local size = (0.6 + 0.35 * (1 + hash(f + 9, flip))) * (1 + 0.5 * bright) * math.clamp((lens - env.At(p0)).Magnitude / 8, 0.35, 1)
			local p1 = p0 + (way + 0.3 * off(1)).Unit * (0.42 * size)
			local p2 = p1 + (way + 0.7 * along + 0.6 * off(2)).Unit * (0.4 * size)
			local p3 = p2 + (way + 0.7 * off(3)).Unit * (0.45 * size)
			local t1 = p1 + (way - 0.6 * along + 0.7 * off(4)).Unit * (0.3 * size)
			local t2 = t1 + (way + 0.7 * off(5)).Unit * (0.3 * size)
			for j, l in { { p0, p1, 1, 0.7 }, { p1, p2, 0.7, 0.4 }, { p2, p3, 0.4, 0 }, { p1, t1, 0.45, 0.25 }, { t1, t2, 0.25, 0 } } :: { any } do
				draw(first + j, l[1], l[2], l[3] * w, l[4] * w, 0)
			end
			first += FORK
		end
		-- arcs that leap from one bend to another
		for f = 1, ARCS do
			local reach = 3 + (flip + f) % 3
			local k = math.clamp(math.floor((0.5 + 0.5 * hash(f + 3, flip + 1)) * (n - reach)), 0, math.max(n - reach, 0))
			local p0, p1 = nodes[k], nodes[math.min(k + reach, n)]
			local out = (up * hash(f, flip + 1) + side * hash(f, flip + 5)) * (0.55 + 0.3 * bright)
			local was_ = p0
			for j = 1, ARC do
				local u = j / ARC
				local p = p0:Lerp(p1, u) + if j < ARC then out * math.sin(PI * u) + (up * hash(j + f, flip + 7) + side * hash(j + 5 * f, flip + 8)) * 0.1 else Vector3.zero
				draw(first + j, was_, p, 0.5 * burn, 0.5 * burn, 0)
				was_ = p
			end
			first += ARC
		end
		-- the glow hangs through as it does
		for k, e in { { a, span / 3 + V(0, -4 / 3 * sag, 0) }, { b, span / 3 + V(0, 4 / 3 * sag, 0) } } do
			local x = env.Space:VectorToWorldSpace(e[2])
			ends[k].WorldCFrame = CFrame.lookAlong(env.At(e[1]), x, if math.abs(x.Unit.Y) > 0.98 then V(1, 0, 0) else V(0, 1, 0)) * turn(0, PI / 2, 0) -- (a beam leaves along X)
		end
		if glow then
			glow.CurveSize0, glow.CurveSize1 = (span / 3 + V(0, -4 / 3 * sag, 0)).Magnitude, (span / 3 + V(0, 4 / 3 * sag, 0)).Magnitude
			glow.Color = ColorSequence.new(new)
			glow.Transparency = NumberSequence.new(0.5 + 0.38 * bright) -- while the cloud itself flares up its glow would only wash the picture out
		end
		for _, e in sparks do
			e.Color = ColorSequence.new(new:Lerp(WHITE, 0.5), new)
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
