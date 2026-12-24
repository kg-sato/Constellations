--!nocheck
-- Cine/HallWays (2026-12-24, docs/FILM_VARIETY.md section 10): the Hall of Wings twice more. SetsHall builds the hall, that section's
-- pets in stone and himself as the last statue, chooses the way by the page and hands over here.
--   way 2, The ride: he tickles a stone paw until its giant wakes, sniffs at him and throws him onto its head; it leaps down and
--     gallops through the hall with him, and every footfall shakes the stone off the next one. Before his own statue it brakes, the
--     light climbs, and from up there he shows it how strong he is, and it does as he does.
--   way 3, The relay: he pulls faces at a giant of stone. It wakes, and they play ball with him, from paw to paw down the hall in one
--     picture without a cut, into the two dark hands of the last one. The light climbs it, and it throws him up for joy.
-- The giants are any kind of animal: every move here goes by the joints and sizes of the pet that stands there (Rig).
local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local Ways = {}

local R, TX = FXKit.recipe, FXKit.T
local V, CF, ANG = Vector3.new, CFrame.new, CFrame.Angles
local smooth, span = Sets.Smooth, Sets.Span
local rad, sin, cos, pi, clamp = math.rad, math.sin, math.cos, math.pi, math.clamp
local ONE = CFrame.identity
local WHITE, GOLD, GILT = Color3.new(1, 1, 1), Color3.fromRGB(244, 170, 44), Color3.fromRGB(255, 190, 72)
local STONE, NIGHT, ASLEEP, PALE = Color3.fromRGB(120, 124, 156), Color3.fromRGB(46, 48, 74), Color3.fromRGB(184, 186, 212), Color3.fromRGB(206, 208, 226)
local DAY = Color3.fromRGB(255, 246, 232)
local SHELL = { STONE, ASLEEP, PALE }

local function X(d)
	return ANG(rad(d), 0, 0)
end
local function Z(d)
	return ANG(0, 0, rad(d))
end
-- a value on its way through marks: { second, value, second, value, ... }, eased from each to the next
local function marks(t, m)
	if t <= m[1] then
		return m[2]
	end
	for i = 3, #m, 2 do
		if t < m[i] then
			return m[i - 1] + (m[i + 1] - m[i - 1]) * smooth((t - m[i - 2]) / (m[i] - m[i - 2]))
		end
	end
	return m[#m]
end
local function bump(t, a, b)
	return sin(pi * span(t, a, b))
end

------------------------------------------------------------------------------------------------------------ a pet's joints

-- every part with its hinge, parents first; hip = where it turns when its front goes up or down
local function rig(m)
	local at, r = m:GetPivot(), { list = {}, parts = {}, cfs = {}, by = {}, turn = {} }
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") then
			local a = p:FindFirstChild("Joint")
			local e = { p = p, off = at:ToObjectSpace(p.CFrame), up = p:GetAttribute("JointParent"), size = p.Size, d = ONE }
			e.j = if a then at:PointToObjectSpace(a.WorldPosition) else e.off.Position
			r.by[p.Name] = e
			table.insert(r.list, e)
		end
	end
	for _, e in r.list do
		e.top = if type(e.up) == "string" and r.by[e.up] ~= e then r.by[e.up] else nil
	end
	local function depth(e)
		local n = 0
		while e.top and n < 9 do
			n, e = n + 1, e.top
		end
		return n
	end
	for _, e in r.list do
		e.depth = depth(e)
	end
	table.sort(r.list, function(a, b)
		return a.depth < b.depth
	end)
	for i, e in r.list do
		r.parts[i] = e.p
	end
	local l, k = r.by.LegHL or r.by.LegL, r.by.LegHR or r.by.LegR
	r.hip = if l and k then (l.j + k.j) / 2 else V()
	r.four = r.by.LegFL ~= nil and r.by.LegFR ~= nil and r.by.LegHL ~= nil
	return r
end

-- how far each part is turned from where it rests, for turns by the part's name
local function bend(r, turn)
	for _, e in r.list do
		local d, t = if e.top then e.top.d else ONE, turn[e.p.Name]
		e.d = if t then d * CF(e.j) * t * CF(-e.j) else d
	end
end

local function put(r, base, turn)
	bend(r, turn)
	r.base = base
	for i, e in r.list do
		r.cfs[i] = base * e.d * e.off
	end
	workspace:BulkMoveTo(r.parts, r.cfs, Enum.BulkMoveMode.FireCFrameChanged)
end

-- all four legs: front, its shin, hind, its shin
local function legs(turn, f, fs, h, hs)
	for _, k in { "L", "R" } do
		turn["LegF" .. k], turn["ShinF" .. k], turn["LegH" .. k], turn["ShinH" .. k] = X(f), X(fs), X(h), X(hs)
	end
end

-- its front goes up (+) or down about the hips while the hind legs stand
local function tilt(r, deg)
	return CF(r.hip) * X(deg) * CF(-r.hip)
end

----------------------------------------------------------------------------------------------------------- stone and light

-- out of the stone in one step (the engine takes some frames to dress a mesh again: a change in steps shows halves)
local function strip(e)
	local p = e.p
	p.Color, p.Material = if e.eyes then e.cold else e.c, e.m
	if e.lid then
		p.Transparency = 1
	end
	if e.tile then
		p.TextureID = e.tile
	end
	if e.stone then
		e.stone.Parent = nil
	end
	e.bare = true
end

local function open(s) -- until their picture is there its eyes stay dark: bare they were two bright discs
	s.sees = true
	for _, e in s.parts do
		if e.eyes then
			e.p.Color = e.c
		end
	end
end

-- himself in gold: which part hangs on which joint, so that the giant can move its arms and its head
local function golem(w)
	local g, me, n = w.giant, w.Me, 0
	local from = me.Root.CFrame * CF(0, -me.StandY, 0)
	local at = {}
	for i, kind in if me.rig then me.rig.kinds else {} do
		local m = me.rig.motors[i]
		local c = if m:IsA("Motor6D") then m.Part0.CFrame * m.C0 else m.Attachment0.WorldCFrame
		at[kind] = from:PointToObjectSpace(c.Position) * g.k
	end
	g.joint, g.by = at, {}
	for _, d in me.Model:GetDescendants() do
		if d:IsA("BasePart") and d ~= me.Root and d.Transparency < 1 then
			n += 1
			local e = g.list[n]
			local side = if string.find(d.Name, "^Left") then "L" elseif string.find(d.Name, "^Right") then "R" else nil
			e.rest = g.base:ToObjectSpace(e.low or e.at)
			if side and string.find(d.Name, "Arm") or side and string.find(d.Name, "Hand") then
				e.arm = side .. "Arm"
				e.fore = if string.find(d.Name, "LowerArm") or string.find(d.Name, "Hand") then side .. "Elbow" else nil
			end
			g.by[d.Name] = e
			if d:FindFirstChildOfClass("WrapLayer") and not e.head then
				e.p.Transparency = 1 -- clothes that are cut to fit hang stiff on the giant, beside its arms
			elseif d == me.Head then -- his painted face, on gold too
				g.face = {}
				local worn = d:FindFirstChildOfClass("SurfaceAppearance")
				for _, x in d:GetChildren() do
					if x:IsA("Decal") then
						x:Clone().Parent = e.p
					end
				end
				if worn then
					worn = worn:Clone()
					worn.Parent = e.p
					table.insert(g.face, { worn, "Color" })
				elseif d:IsA("MeshPart") and d.TextureID ~= "" then -- the skin's own colours tinted: its lines stay dark
					worn = Instance.new("Decal")
					worn.Texture, worn.Parent = d.TextureID, e.p
					table.insert(g.face, { worn, "Color3" })
				end
			end
		end
	end
	g.parts, g.cfs = {}, {}
	for i, e in g.list do
		g.parts[i] = e.p
	end
end

local function turned(at, deg)
	return CF(at) * ANG(rad(deg.X), rad(deg.Y), rad(deg.Z)) * CF(-at)
end

-- pose = the turns of LArm RArm LElbow RElbow Neck in degrees
local function golemArms(g, pose)
	local at, t = g.joint, {}
	for _, s in { "L", "R" } do
		local a, b = at[s .. "Arm"], at[s .. "Elbow"]
		if a then
			t[s .. "Arm"] = turned(a, pose[s .. "Arm"] or V())
			t[s .. "Elbow"] = if b then t[s .. "Arm"] * turned(b, pose[s .. "Elbow"] or V()) else t[s .. "Arm"]
		end
	end
	return t
end

-- lean = the whole of it bent forward about its feet
local function golemPose(g, pose, lean)
	local base, t = g.base * X(-lean), golemArms(g, pose)
	local neck = if g.joint.Neck then turned(g.joint.Neck, pose.Neck or V()) else ONE
	for i, e in g.list do
		local d = if e.head then neck elseif e.fore then t[e.fore] elseif e.arm then t[e.arm] else nil
		g.cfs[i] = if d then base * d * e.rest else base * e.rest
	end
	workspace:BulkMoveTo(g.parts, g.cfs, Enum.BulkMoveMode.FireCFrameChanged)
	g.now = base
end

-- one picture of a list { { second, pose, seconds into it } }, the turns blended
local KEYS = { "LArm", "RArm", "LElbow", "RElbow", "Neck" }
local function posed(acts, T)
	local out, n = {}, 1
	for i, a in acts do
		n = if T >= a[1] then i else n
	end
	local e = smooth((T - acts[n][1]) / acts[n][3])
	for _, k in KEYS do
		out[k] = ((if acts[n - 1] then acts[n - 1][2][k] else nil) or V()):Lerp(acts[n][2][k] or V(), e)
	end
	return out
end

-- the hall's lights, the sky and the last statue: the same course as in SetsHall, by the marks of this way (k = rise, open, snap)
local function hall(w, T, dt, k)
	local S, g = w.Set, w.giant
	w.flash = math.max(0, w.flash - dt * 2.6)
	local dark = 1 - 0.9 * smooth(span(T, k.hush, k.hush + 0.4)) * (1 - smooth(span(T, k.hero, k.hero + 0.9)))
	local lights = 0
	for _, s in w.statues do
		local u = span(T, s.at, s.at + 0.3)
		lights += if u > 0 then 1 else 0
		if u ~= s.shone or dark ~= s.dim then
			s.shone, s.dim = u, dark
			Sets.Paint(s.trim, NIGHT:Lerp(s.color:Lerp(WHITE, 0.22):Lerp(NIGHT, 0.46), u * dark))
			Sets.Paint(S.run[s.i - 1], NIGHT:Lerp(w.accent:Lerp(NIGHT, 0.4), u * dark))
			s.lamp.Brightness = (s.glow or 2.9) * dark
		end
		if u > 0 and not s.awake then
			s.awake = true
			if not s.slow then
				for _, e in s.parts do
					strip(e)
				end
			end
		end
		if s.awake and not s.sees and T > (s.eyesAt or s.at + 0.5) then
			open(s)
		end
	end
	Sets.Paint(S.sun, NIGHT:Lerp(w.accent, if T > 0.5 then 1 else 0):Lerp(WHITE, 0.25 + 0.4 * w.flash))
	w.day += ((if T >= k.open then 1 else 0.65 * lights / #w.statues) - w.day) * math.min(1, 3 * dt)
	local sky = math.floor(w.day * 24 + 0.5) / 24
	if sky ~= w.sky then
		w.sky = sky
		local c = NIGHT:Lerp(WHITE, 0.8):Lerp(w.accent, 0.1):Lerp(DAY, sky)
		Sets.Paint(S.clouds, c)
		S.mist.Set(c:Lerp(WHITE, 0.3), 0.85)
		S.curtain.Set(w.accent:Lerp(GOLD, 0.45), 0.6 * smooth((sky - 0.65) / 0.35))
	end
	-- the light climbs it from the feet to the crown, then its wings open
	local front = -14 + (w.kit.TALL + 70) * span(T, k.rise, k.open)
	if front ~= g.front then
		g.front = front
		for _, e in g.list do
			local u = smooth((front - e.y) / 14)
			if u ~= e.u then
				e.u = u
				e.p.Color = ASLEEP:Lerp(GOLD, u):Lerp(WHITE, 0.4 * sin(pi * u))
				e.p.Material = if u > 0.5 then Enum.Material.SmoothPlastic else Enum.Material.Marble
				e.p.Reflectance = 0.16 * u
			end
		end
		Sets.Paint(S.ring, NIGHT:Lerp(GOLD, smooth((front + 14) / 20)))
		for _, x in g.face or {} do
			x[1][x[2]] = ASLEEP:Lerp(GILT, smooth((front - 0.9 * w.kit.TALL) / 14))
		end
	end
	local lit = smooth((front - w.kit.TALL * 0.7) / 40)
	if lit ~= g.lit then
		g.lit = lit
		for _, e in g.wings.all do
			e.p.Color = ASLEEP:Lerp(if e.glow then GOLD:Lerp(WHITE, 0.35) else GOLD, lit)
			e.p.Material = if lit > 0.5 then Enum.Material.SmoothPlastic else Enum.Material.Marble
			e.p.Reflectance = 0.16 * lit
		end
		for _, e in g.gilt do
			e.s.Color = ASLEEP:Lerp(if e.glow then GILT:Lerp(WHITE, 0.4) else GILT, lit)
		end
	end
	local o, settle = smooth(span(T, k.open, k.snap)), 7 * bump(T, k.snap, k.snap + 0.5)
	local back = (g.now or g.base) * g.base:ToObjectSpace(g.back)
	if o ~= g.o or settle ~= g.settle or back ~= g.backAt then
		g.o, g.settle, g.backAt = o, settle, back
		g.wings:Pose(back, 26 * o - settle, 74 * (1 - o) - 8 * o, 16 * o - settle * 1.4, 80 * (1 - o) - 12 * o, g.ws)
	end
end

-- the last statue: the light climbs it, its wings open, the words; k = the marks of the way
local function lights(w, k, cue)
	local FX, kit = w.FX, w.kit
	local function sound(t, key, opts)
		cue(t, { Sfx = key, Opts = opts })
	end
	local function world(x, y, z)
		return w.Space * V(x, y, z)
	end
	sound(k.rise, "RiserShort", { Land = k.open - k.rise })
	sound(k.rise, "SparkleRise")
	sound(k.rise + 0.05, "StoneRise", { Volume = 0.6 })
	cue(k.rise, { Do = function()
		Sets.Look({ Light = kit.light(1) }, 0.9)
		FX.Stream({ From = function()
			return world(0, 20, kit.ROUND.Z)
		end, To = function()
			return world(0, 18 + kit.TALL, kit.ROUND.Z)
		end, N = 34, Sec = 0.6, Over = 0.5, Arc = 34, R = 52, Size = { 1, 3 }, Colors = { GOLD, WHITE, w.accent }, Glow = true })
	end })
	cue(k.open, { Sfx = "HitBoom", Shake = { 1.7, 0.7 }, Do = function()
		local p = w.giant.back.Position
		w.Flash(GOLD, 0.28)
		FX.Burst("HallOpen", function()
			return FXKit.layers(Sets.Core(90), R.embers(44, 120), R.twinkles(26))
		end, p, GOLD, 1)
		FX.Ring({ At = world(0, 18, kit.ROUND.Z), R0 = 40, R1 = 150, Sec = 1, H = 26, Color = GOLD })
		FX.Chunks({ At = p + V(0, 10, 20), N = 34, R = 46, Dir = V(0, 0.5, 1), Spread = 1.2, Speed = 90, Size = { 2, 6 }, Life = 1.9, G = 60, Colors = { STONE, ASLEEP, GOLD } })
		w.flash = 1
	end })
	sound(k.open, "WingUnfurl")
	sound(k.open, "ChoirHit")
	sound(k.open + 0.02, "StormGust", { Volume = 0.6 })
	sound(k.snap, "WingFlapBig")
	cue(k.hero, { Keep = true, Do = function()
		kit.Words(w.St, UDim2.fromScale(0.5, 0.645))
	end })
	sound(k.hero, "Fanfare")
end

-- what stands in the picture: the sea under the hall or round the temple, the far peaks, the two columns before the temple
local function stage(w, temple, both)
	local S = w.Set
	w.Show(S.before, not temple or both)
	w.Show(S.beyond, temple or both)
	w.Show(S.peak, temple or both)
	if (temple or both) ~= S.away then
		S.away = temple or both
		for _, m in S.door do
			m.Parent = if S.away then nil else w.Folder
		end
	end
end

local function near(w, far)
	local z = workspace.CurrentCamera.CFrame.Position.Z
	for _, s in w.statues do
		local on = s.keep or math.abs(z - s.cf.Position.Z) < far
		if on ~= s.near then
			s.near = on
			s.m.Parent, s.lamp.Enabled = if on then w.Folder else nil, on
		end
	end
end

-- stands a statue on another bay, narrower if it must leave the middle of the hall free; yaw = how far it is turned to the middle
local function stand(w, s, i, side, wide, x, yaw)
	local S, z = w.Set, w.kit.bayZ(i - 1)
	local b = S.plinth[i]
	s.i, s.side, s.z, s.trim, s.lamp, s.x = i, side, z, b.trim, b.lamp, x
	b.m.Parent = w.Folder
	b.m:PivotTo(w.Space * CF(side * 72, 36, z) * ANG(0, pi, 0))
	local box, ext = s.m:GetBoundingBox()
	local k = math.min(1, wide / ext.X)
	if k < 1 then
		s.m:ScaleTo(s.m:GetScale() * k)
	end
	s.tall, s.deep, s.wide = ext.Y * k, ext.Z * k, ext.X * k
	s.cf = w.Space * CF(side * x, 36, z)
	-- turned to the middle as far as its nose stays out of it
	s.yaw = yaw or clamp((x - 37 - s.wide / 2) / (s.deep / 2), 0.05, 0.42)
	s.m:PivotTo(s.cf * ANG(0, pi - side * s.yaw, 0))
	s.lamp.Parent.Position, s.lamp.Color = s.cf.Position + (if yaw then V(-side * (0.5 * s.deep + 14), 0.7 * s.tall, 24) else V(-side * 26, 0.64 * s.tall, 0.5 * s.deep + 26)), DAY:Lerp(s.color, 0.12)
	s.r = rig(s.m)
	for _, e in s.parts do
		e.y = (e.p.Position.Y - s.cf.Position.Y) / s.tall
	end
end

-- it bursts out of its stone, and the shell drops round it like plaster
local function wakes(w, s, before, share)
	local c = s.cf.Position
	w.FX.Burst("HallWake", function()
		return FXKit.layers(Sets.Core(80), R.twinkles(16), R.embers(26, 80))
	end, c + before, s.color, 1)
	w.FX.Chunks({ At = c + V(0, 0.55 * s.tall, 0), N = 24, R = 0.5 * s.wide, Dir = V(-s.side * 0.35, 0.5, 0.3), Spread = 1.4, Speed = 46, Size = { 3, 9 }, Life = 1.4, G = 110, Colors = SHELL })
	w.flash = 0.7
	Sets.Look({ Light = w.kit.light(share * 0.7, true) }, 0.25)
end

-- it looks at a point with its head, as far as a neck goes, and slowly: it is a hundred studs tall
local function gaze(s, point, dt, turn, most)
	local h = s.r.by.Head
	if not h then
		return
	end
	local d = (s.r.base * CF(h.j)):PointToObjectSpace(point)
	local flat = math.sqrt(d.X * d.X + d.Z * d.Z)
	local yaw, up = clamp(math.atan2(-d.X, -d.Z), -most, most), clamp(math.atan2(d.Y - 0.3 * h.size.Y, flat), -0.35, 0.5)
	local a = 1 - math.exp(-dt * 7)
	s.gy, s.gp = (s.gy or 0) + (yaw - (s.gy or 0)) * a, (s.gp or 0) + (up - (s.gp or 0)) * a
	turn.Head = ANG(0, s.gy, 0) * ANG(s.gp, 0, 0) * (turn.Head or ONE)
end

------------------------------------------------------------------------------------------------------------ way 2: the ride

-- who carries him: narrow, on four legs, a head one can sit on. First where he sits, from the pivot in studs of the pet as it is; then
-- in studs of the hall from that seat: its brow, where the brake throws him; from his feet at the end: the lens behind him and where it
-- draws back to; from the seat again: the lens before him on the ride (x to the side of the middle, at its start and at its end), all
-- clear of horns, ears, manes and halos; and last where he flutters up to if one does not see past its ears from the brow
local SEAT = {
	CloudPuppy = { V(0, 3.67, -0.9), V(-7.6, 0, -11.6) },
	SkyUnicorn = { V(0.05, 4.01, -0.79), V(0, -1, -6), nil, nil, V(6.5, 5.2, -11), V(6, 4.8, -13) },
	SparkWolf = { V(0, 3.45, -0.89), V(0, -3.6, -5), nil, nil, nil, nil, V(0, 0.1, 1) },
	MechaDog = { V(0, 4.19, -1), V(-6, 0, -6), V(8, 2, 11), V(18, 15, 40) },
	LunarWolf = { V(0, 4.5, -2.08), V(-3, -1, -2), nil, nil, nil, nil, V(-10.9, 16.1, 7.5) }, -- on the tip of its ear
	CosmicLion = { V(0, 4.3, -1.95), V(-6.4, -2, -0.8), V(20, 7, 21), V(34, 14, 42) },
	DuneCamel = { V(0, 3.95, -1.07), V(-8, 0, -8), V(7, 7, 18), V(23, 18, 40) },
	GlacierOx = { V(0, 4.2, -0.98), V(0, -2, -3.5), V(13, 5.5, 18) },
	BeamCow = { V(0, 4.62, -1.42), V(-5, 0, -5), V(8, 3.5, 15), V(18, 15, 45) },
	HopliteBoar = { V(0, 5.73, -1), V(-4, 10.2, -11.6), nil, nil, V(6.5, 4, -17), V(-3, 3.5, -17) }, -- on the ring over its head
	AriesRam = { V(0, 5.71, -1.83), V(-4.4, 0, -4.4) },
	QuasarPangolin = { V(0, 2.81, -2.12), V(-3, 12.2, -2.4), V(13, 1, 21), V(18, 9, 45) }, -- on its ring too
}
local D = { wake = 1.75, face = 2.75, blow = 3.85, scoop = 4.45, air = 4.6, sit = 5.6, leap = 6.1, boom = 6.75, high = 7, front = 8.2, head = 9.5, halt = 11.1, hush = 11.7, rise = 12, open = 12.85, snap = 13.15, hero = 13.5, Length = 16.45 }
local LAST = -700 -- where the last leap lands; from there it slides to the steps of the temple

-- his own poses, degrees
local TICKLE = { Root = V(-16), Waist = V(-14), Neck = V(26), LArm = V(74, 0, 8), RArm = V(74, 0, -8), LElbow = V(20), RElbow = V(20), LLeg = V(52, 0, -10), RLeg = V(8, 0, 10), LKnee = V(-62), RKnee = V(-30) }
local STARES = { Root = V(6), Waist = V(6), Neck = V(16), LArm = V(-18, 0, -20), RArm = V(-18, 0, 20), LElbow = V(30), RElbow = V(30), LLeg = V(-10, 0, -7), RLeg = V(12, 0, 7), LKnee = V(-6), RKnee = V(-14) }
local HELLO = { Root = V(4), Waist = V(4), Neck = V(14, 0, 8), LArm = V(-14, 0, -14), RArm = V(64, 0, 22), LElbow = V(20), RElbow = V(92), LLeg = V(-6, 0, -6), RLeg = V(8, 0, 6), LKnee = V(-6), RKnee = V(-10) }
local ASTRIDE = { Waist = V(-4), Neck = V(4), LArm = V(26, 0, -26), RArm = V(26, 0, 26), LElbow = V(24), RElbow = V(24), LLeg = V(78, 0, -28), RLeg = V(78, 0, 28), LKnee = V(-34), RKnee = V(-34) }
local QUEEN = { Waist = V(2), Neck = V(4, 0, -6), LArm = V(20, 0, -20), RArm = V(90, 0, 72), LElbow = V(30), RElbow = V(104), LLeg = V(78, 0, -24), RLeg = V(78, 0, 24), LKnee = V(-30), RKnee = V(-30) }
local WHEE = { Waist = V(8), Neck = V(10), LArm = V(0, 0, -124), RArm = V(0, 0, 124), LElbow = V(10), RElbow = V(10), LLeg = V(96, 0, -34), RLeg = V(96, 0, 34), LKnee = V(-8), RKnee = V(-8) }
local CLINGS = { Root = V(-58), Waist = V(4), Neck = V(52), LArm = V(150, 0, -20), RArm = V(150, 0, 20), LElbow = V(20), RElbow = V(20), LLeg = V(6, 0, -16), RLeg = V(6, 0, 16), LKnee = V(-20), RKnee = V(-34) }
local LEANS = { Waist = V(-10), Neck = V(36), LArm = V(-50, 0, -14), RArm = V(-50, 0, 14), LElbow = V(6), RElbow = V(6), LLeg = V(22, 0, -5), RLeg = V(-14, 0, 5), LKnee = V(-26), RKnee = V(-4) }
local FLEX = { Waist = V(4), Neck = V(2), LArm = V(90, 0, -96), RArm = V(90, 0, 96), LElbow = V(108), RElbow = V(108), LLeg = V(6, 0, -18), RLeg = V(6, 0, 18), LKnee = V(-14), RKnee = V(-14) }
local FLEX2 = { Waist = V(4, 8), Neck = V(2, 56), LArm = V(90, 0, -102), RArm = V(90, 0, 82), LElbow = V(124), RElbow = V(94), LLeg = V(20, 0, -16), RLeg = V(-6, 0, 18), LKnee = V(-30), RKnee = V(-12) } -- and what a muscle that is

local function rideMount(w)
	local best, much
	for _, s in w.statues do
		local r = rig(s.m)
		local ext = s.m:GetExtentsSize()
		local v = if SEAT[s.def.Id] then 9 else (if r.four then 4 else 0) + (if r.by.Head then 3 else 0) + 40 / ext.X
		if not much or v > much then
			best, much = s, v
		end
	end
	return best
end

local function ride(w, kit)
	local S, me, FX, st = w.Set, w.Me, w.FX, w.St
	local list = w.statues
	local first = list[1].i
	local m = rideMount(w)
	table.remove(list, table.find(list, m))
	table.insert(list, 1, m)
	for n, s in list do
		local i = first + n - 1
		stand(w, s, i, if i % 2 == 0 then 1 else -1, if n == 1 then 58 else 70, 74)
	end
	local r, side, N = m.r, m.side, #list - 1 -- N leaps: one to each of the others
	local per, step = (D.halt - D.boom) / N, kit.bayZ(0) - kit.bayZ(1)
	local own, h = SEAT[m.def.Id] or {}, r.by.Head or r.list[1]
	local seat = if own[1] then own[1] * m.m:GetScale() else h.off.Position + V(0, h.size.Y / 2, 0)
	local brow = seat + (own[2] or V(-5, 0, -6))
	local top = if own[7] then seat + own[7] else brow
	local eye, back = top + (own[3] or V(10, 2.5, 18)), top + (own[4] or V(23, 15, 40))
	local before, after = own[5] or V(5.5, 5.2, -12), own[6] or V(-3, 4.6, -12.5)
	before, after = V(-side * before.X, before.Y, before.Z), V(-side * after.X, after.Y, after.Z)
	local shinF, shinH = r.by[if side > 0 then "ShinFR" else "ShinFL"] or r.by[if side > 0 then "LegFR" else "LegFL"] or r.list[1], r.by.ShinHL or r.by.LegHL
	local A, B = V(side * 74, 36, m.z - (if first == 1 then 13 else 0)), V(-side * 6, 0, LAST + step * N) -- in the first bay clear of the arch of the gate
	local STAND = -76 -- its front paws come to stand so far before the last statue's middle, on the second step
	local stop = kit.ROUND.Z - STAND - shinF.off.Z
	local up = math.deg(math.asin(clamp(12 / math.max(r.hip.Z - shinF.off.Z, 24), 0, 0.42)))
	m.slow, m.at, m.eyesAt, m.keep = true, D.wake, D.wake + 1, true
	for n, s in list do
		if n > 1 then
			s.at = D.boom + per * (n - 1)
		end
	end

	-- where it stands and how its limbs are turned at a second of the film
	local turn = r.turn
	local function mount(T)
		table.clear(turn)
		local legs = { 0, 0, 0, 0 } -- front leg, front shin, hind leg, hind shin
		local base, nod, ears, tail = nil, 0, 0, 0
		if T < D.leap then
			local b = marks(T, { 2.35, 0, 3.2, 1, D.scoop, 1, D.scoop + 0.22, 0 })
			local toss = bump(T, D.scoop, D.scoop + 0.62)
			local c = marks(T, { D.sit, 0, D.sit + 0.09, 0.5, D.sit + 0.3, 0, D.leap - 0.3, 0, D.leap - 0.05, 1 })
			local a = -20 * b + 9 * toss - 4 * c
			base = CF(A) * ANG(0, pi - side * m.yaw, 0) * CF(0, -6 * c, 12 * b) * tilt(r, a)
			nod = -27 * b + 34 * toss + 12 * c
			legs = { -a + 62 * b + 38 * c, 28 * b - 74 * c, -a - 38 * c, 74 * c }
			ears = 26 * toss - 16 * c
			tail = 20 * sin(T * 13) * smooth(span(T, 2.6, 3))
		elseif T < D.boom then
			local u = span(T, D.leap, D.boom)
			local a = marks(u, { 0, 0, 0.25, 16, 1, -10 })
			base = CF(A:Lerp(B, u) + V(0, 80 * u * (1 - u), 0)) * ANG(0, pi - side * (m.yaw + (pi - m.yaw) * smooth(u)), 0) * tilt(r, a)
			nod = -0.5 * a
			legs = { marks(u, { 0, 30, 0.4, 46, 1, 26 }), marks(u, { 0, -60, 0.3, 0, 1, 0 }), marks(u, { 0, -40, 0.4, -40, 1, 24 }), marks(u, { 0, 60, 0.3, 0, 1, 0 }) }
			ears, tail = 34 * (0.5 - u), 20 * sin(T * 13)
		elseif T < D.halt then -- one leap to a bay: down on all fours, off again
			local n = (T - D.boom) / per
			local q = n % 1
			local u = math.max(0, (q - 0.3) / 0.7)
			local a = marks(q, { 0, -7, 0.15, 0, 0.3, 8, 0.65, 0, 1, -7 })
			local low = if q < 0.3 then sin(pi * q / 0.3) else 0
			local y = if q < 0.3 then -5 * low else 68 * u * (1 - u)
			base = CF(B.X * (1 - smooth(n)) + 4 * sin(n * 2.4), y, B.Z - step * n) * ANG(0, 0, rad(2.4 * sin(n * pi))) * tilt(r, a)
			nod = -0.8 * a - 5 * low
			legs = { marks(q, { 0, 28, 0.3, -34, 0.62, 50, 1, 28 }) + 30 * low, -56 * low, marks(q, { 0, 36, 0.3, -44, 0.5, -55, 0.85, 20, 1, 36 }) - 30 * low, 56 * low }
			ears = if q < 0.3 then -24 * q / 0.3 else 60 * (u - 0.4)
			tail = 22 * sin(T * 12)
		else -- its paws slide to the steps, it climbs the first two and looks up
			local u = 1 - (1 - span(T, D.halt, D.halt + 0.75)) ^ 2
			local on = smooth(span(T, D.halt + 0.62, D.halt + 1))
			local a = marks(T, { D.halt, -7, D.halt + 0.25, -13, D.halt + 0.6, 2 }) * (1 - on) + up * on
			base = CF(4 * sin(N * 2.4) * (1 - u), 0, LAST + (stop - LAST) * u) * ANG(0, 0, rad(2.4 * sin(N * pi) * (1 - u))) * tilt(r, a)
			local y = marks(T, { D.halt + 1, 0, D.open, 4, D.hero, 0 })
			nod = -0.75 * a + marks(T, { D.halt, 0, D.halt + 0.25, 16, D.halt + 0.7, 0 }) + y
			local lift = bump(T, D.halt + 0.6, D.halt + 1)
			legs = { -a + 34 * (1 - u) + 40 * lift, -60 * lift, -a - 26 * (1 - on) * u, 40 * (1 - on) * u }
			ears = marks(T, { D.halt, 30, D.halt + 0.4, -14, D.halt + 0.8, 0, D.open, 0, D.open + 0.15, -40, D.hero, 0 })
			tail = 18 * sin(T * 9) * smooth(span(T, D.hero, D.hero + 0.4))
		end
		for _, s in { "L", "R" } do
			local late = if s == "L" then 1 else 0.86
			turn["LegF" .. s], turn["ShinF" .. s] = X(legs[1] * late), X(legs[2])
			turn["LegH" .. s], turn["ShinH" .. s] = X(legs[3] * late), X(legs[4])
			turn["Leg" .. s] = if r.four then nil else X(legs[3])
			turn["Ear" .. s] = X(ears)
		end
		turn.Head, turn.Tail = X(nod), ANG(rad(0.4 * ears), rad(tail), 0)
		return w.Space * base
	end
	local function headOf(T) -- the head as it is turned at a second, and the seat on it
		local base = mount(T)
		bend(r, turn)
		local h = r.by.Head or r.list[1]
		return base * h.d, base * h.d * h.off, h.size
	end
	w.mount, w.seat, w.brow, w.top, w.headOf = mount, seat, brow, top, headOf

	-- where he stands: at the paw; before its nose; sitting there
	local foot = w.Space * CF(A) * ANG(0, pi - side * m.yaw, 0) * shinF.off
	local floor = (w.Space * V(0, 36, 0)).Y
	local coat, wide1 = r.by.Body, shinF.size.X / 2 + 3
	if coat and coat.off.Y - coat.size.Y / 2 < 8 then -- it hangs down to the ground: he stands beside that
		wide1 = math.max(wide1, coat.size.X / 2 + 0.8 - math.abs(shinF.off.X))
	end
	local p1 = foot * V(side * wide1, 0, -0.4 * shinF.size.Z)
	p1 = V(p1.X, floor, p1.Z)
	local _, hcf, hs = headOf(3.6)
	local nose = hcf * V(0, -0.25 * hs.Y, -hs.Z / 2)
	local edge = (w.Space * V(0, 0, m.z + 55)).Z
	local p2 = V(nose.X - side * 1.5, floor, math.min(nose.Z + 8, edge - 3.5))
	local p3 = V(p2.X, floor, math.min(p2.Z + 3.6, edge))
	w.stands = { at = CFrame.lookAt(p1, p1 + V(side, 0, 0.6)), before = CFrame.lookAt(p2, p2 - V(0, 0, 1)), sits = p3 }

	local shots, cues = {}, {}
	local function shot(o)
		table.insert(shots, o)
	end
	local function cue(t, o)
		o.At = t
		table.insert(cues, o)
	end
	local function sound(t, key, opts)
		cue(t, { Sfx = key, Opts = opts })
	end
	local function world(x, y, z)
		return w.Space * V(x, y, z)
	end
	local function dust(at, n, rr, out, size, alpha)
		FX.Dust({ At = at, N = n, R = rr, Out = out, S0 = size * 0.3, S1 = size, Life = 1.1, Color = WHITE:Lerp(w.accent, 0.15), Alpha = alpha or 0.5 })
	end

	-------- the pictures
	local h1 = shinF.size.Y
	local function set(p)
		return w.Space:PointToObjectSpace(p)
	end
	-- 1: down from a sleeping face of stone, past its chest, to its paw: there he is, tickling it
	local down = Sets.Curve({ set(V(foot.X - side * 34, floor + 70, foot.Z + 112)), set(V(foot.X - side * 22, floor + 46, foot.Z + 88)), set(p1 + V(-side * 6, 14, 46)), set(p1 + V(side * 2.5, 3, 15.5)) })
	shot({ At = 0, Cam = function()
		return w.Space * (down(smooth(span(w.Film.T, 0.15, 1.3)))) + V(-side * 6, -1, 9) * smooth(span(w.Film.T, D.wake + 0.1, D.face)) - V(0, 0, 1.5 * span(w.Film.T, 1.2, D.wake))
	end, Look = function()
		local u = smooth(span(w.Film.T, 0.15, 1.2))
		return V(foot.X, floor + 58, foot.Z + 20):Lerp(p1 + V(side * 2.4, 3.2, 0), u) + V(side * 2, 4.5, 0) * smooth(span(w.Film.T, D.wake + 0.1, D.face))
	end, Mm = { 24, 27 }, Hand = 0.15, Grade = { Tint = Color3.fromRGB(222, 224, 255), Contrast = 0.12, Saturation = 0, In = 0.1 } })
	-- 2: from the side: a head as big as a house comes down to him and sniffs
	shot({ At = D.face, Cam = { set(p2 + V(-side * 50, 12, 14)), set(p2 + V(-side * 43, 8, 15)) }, Look = { set(p2 + V(side * 2, 22, -13)), set(p2 + V(0, 14, -9)) }, Mm = { 22, 25 }, Hand = 0.2, Ease = "Out" })
	-- 3: up he goes, the lens with him; he comes down between its ears
	shot({ At = D.air - 0.02, Cam = function()
		local T = w.Film.T
		local u = smooth(span(T, D.air, D.sit))
		return V(foot.X - side * (92 - 26 * u), math.max(floor + 14, me.Root.Position.Y * 0.8 + (floor + 60) * 0.2), foot.Z + 58 - 10 * u)
	end, Look = function()
		return me.Root.Position:Lerp(V(foot.X, floor + 0.75 * m.tall, foot.Z + 10), 0.3)
	end, Mm = { 28, 38 }, Hand = 0.3, Soft = 0.12 })
	-- 4: from the carpet: it leaps down before the lens
	shot({ At = D.leap - 0.18, Cam = { V(side * 9, 4, B.Z - 74), V(side * 7, 3, B.Z - 70) }, Look = { V(side * 30, 62, m.z), V(-side * 4, 34, B.Z) }, Mm = { 20, 18 }, Hand = 0.5, Ease = "InOut" })
	local function run()
		return B.Z - step * (w.Film.T - D.boom) / per
	end
	-- 5: under the ribs of the roof behind them: off they go between the rows, those before them still asleep
	shot({ At = D.high, Cam = function()
		local u = span(w.Film.T, D.high, D.front)
		return w.Space * V(-side * (64 - 24 * u), 214 - 22 * u, run() + 168 - 10 * u)
	end, Look = function()
		return w.Space * V(0, 66, run() - 14)
	end, Mm = { 25, 29 }, Hand = 0.3, Roll = { -4, 3 } })
	-- 6: a giant at full gallop at the lens; it goes up its face, over the brow, and there he sits. From there on it rides with him,
	-- behind him the hall wakes; when the giant brakes he slides up to the glass
	shot({ At = D.front, Cam = function()
		local T = w.Film.T
		local u = span(T, D.front, D.head)
		local far = w.Space * V(side * (16 - 12 * u), 22 + 92 * smooth(u) + 10 * u, run() - 150 + 62 * smooth(u))
		local h = headOf(T)
		local on = h * (seat + before:Lerp(after, smooth(span(T, D.head, D.halt))))
		local close = h * (brow + V(after.X * 1.3, 2.6, -8.4))
		return far:Lerp(on, smooth(span(T, D.front + 0.75, D.head + 0.1))):Lerp(close, smooth(span(T, D.halt + 0.04, D.halt + 0.36)))
	end, Look = function()
		local T = w.Film.T
		return (w.Space * V(0, 60, run() - 20)):Lerp(me.Head.Position + V(0, 0.2, 0), smooth(span(T, D.front + 0.3, D.front + 1)))
	end, Mm = { 22, 24 }, Hand = 0.3 })
	-- 7: from outside in between two columns: nose to nose they stand there, and the light climbs the last one from the feet to the crown
	shot({ At = D.hush, Cam = { V(-140, 68, kit.ROUND.Z + 26), V(-114, 97, kit.ROUND.Z + 30) }, Look = { V(0, 62, kit.ROUND.Z + 34), V(0, 90, kit.ROUND.Z + 38) }, Mm = { 19, 18 }, Hand = 0.15, Ease = "InOut", Grade = { Tint = Color3.fromRGB(255, 244, 222), Contrast = 0.12, Saturation = 0.1, In = 0.8 } })
	-- 8: behind him on its head: the wind of the great wings; then he turns round to us, and as the lens draws back his giant does
	-- as he does
	local rest = headOf(D.hero)
	local lens, leaves, feet, face = rest * eye, rest * back, rest * top, world(0, 18 + kit.TALL, kit.ROUND.Z + 18)
	local function away()
		return smooth(span(w.Film.T, D.hero + 0.3, D.hero + 2.5))
	end
	local function high(from, q) -- so high it stands, seen from there
		local d = q - from
		return math.atan2(d.Y, V(d.X, 0, d.Z).Magnitude)
	end
	-- as wide as it takes to have him on the words and the golden face under the bar at the top, at the start and at the end
	local wide, most = 21, math.max(high(lens, face) - high(lens, feet), high(leaves, face) - high(leaves, feet))
	while wide > 17 and math.atan(3 / wide) + math.atan(9.2 / wide) < most do
		wide -= 0.5
	end
	shot({ At = D.open - 0.04, Cam = function()
		return lens:Lerp(leaves, away())
	end, Look = function()
		local T, u = w.Film.T, away()
		local at = lens:Lerp(leaves, u)
		local storm = 1 - smooth(span(T, D.snap + 0.06, D.hero - 0.02)) -- then he may be lower: over him the great wings open
		local pitch = math.max(high(at, feet) + math.atan((3 + 3.6 * storm) / wide), high(at, face) - math.atan(9.2 / wide))
		local c = CFrame.lookAt(at, V(feet.X, at.Y, feet.Z)) * ANG(0, rad(9 * u - 23), 0) * ANG(pitch, 0, 0)
		return at + c.LookVector * 40
	end, Mm = wide, Hand = 0.15, Grade = { Tint = Color3.fromRGB(255, 246, 226), Contrast = 0.08, Saturation = 0.12, In = 0.4 } })

	-------- what happens
	sound(0, "BedTemple")
	sound(0, "CueWonder", { Land = D.open })
	for i = 0, 3 do
		sound(0.7 + 0.2 * i, "FeatherPat", { Pitch = 1.3 + 0.1 * (i % 2) })
	end
	sound(1.32, "LeafGiggle", { Pitch = 0.6 })
	sound(D.wake - 0.12, "MarbleCrack", { Volume = 0.8 })
	cue(D.wake, { Sfx = "RevealPop", Opts = { Pitch = 0.8, Volume = 0.6 }, Shake = { 0.35, 0.3 }, Do = function()
		FX.Chunks({ At = foot.Position + V(-side * 2, 0.2 * h1, 4), N = 14, R = 0.4 * shinF.size.X, Dir = V(-side * 0.4, 0.8, 1), Spread = 0.8, Speed = 16, Size = { 0.4, 1.6 }, Life = 1.1, G = 40, Near = 12, Colors = SHELL })
		w.flash = 0.5
		Sets.Look({ Light = kit.light(0.18, true) }, 0.3)
	end })
	sound(D.wake + 0.05, "HarpGliss", { Volume = 0.7 })
	for i, y in { 0.3, 0.55, 0.85 } do -- the colour runs up it and the stone falls off
		cue(D.wake + 0.95 * y, { Sfx = "HitGlass", Opts = { Volume = 0.25, Pitch = 0.75 + 0.12 * i }, Do = function()
			local p = V(foot.X, floor + y * m.tall, foot.Z)
			FX.Chunks({ At = p, N = 16, R = 0.34 * m.wide, Dir = V(-side * 0.3, -0.1, 0.8), Spread = 1, Speed = 30, Size = { 1.5, 5 }, Life = 1.3, G = 70, Colors = SHELL })
		end })
	end
	sound(D.wake + 0.5, "RockDebris", { Volume = 0.35 })
	sound(2.4, "StoneTurn", { Volume = 0.5, Pitch = 1.2 })
	sound(2.9, "MonsterBreath", { Volume = 1.3, Pitch = 1.3 })
	cue(D.blow, { Sfx = "BreathPuff", Opts = { Pitch = 0.7 }, Shake = { 0.4, 0.3 }, Do = function()
		FX.Dust({ At = nose, N = 12, R = 3, Out = 24, S0 = 2, S1 = 7, Life = 0.9, Color = WHITE, Alpha = 0.55, Dir = V(0, -0.15, 1), Spread = 0.35 })
	end })
	sound(D.blow + 0.32, "BodyThud", { Volume = 0.4, Pitch = 1.4 })
	sound(D.blow + 0.32, "PillowPat")
	sound(D.scoop, "WhooshFast")
	cue(D.air, { Sfx = "MoonBoing", Shake = { 0.4, 0.2 }, Do = function()
		dust(p3, 8, 2, 14, 5)
	end })
	sound(D.air + 0.5, "SlideWhistleDown", { Land = 0.5 })
	cue(D.sit, { Sfx = "PillowPat", Do = function()
		local h = headOf(D.sit)
		dust((h * CF(seat)).Position, 6, 1.5, 9, 3)
	end })
	sound(D.sit + 0.04, "BodyThud", { Volume = 0.45, Pitch = 1.2 })
	sound(D.leap - 0.06, "WhooshBig", { Land = 0.5 })
	sound(D.leap, "ClothRush", { Volume = 0.6 })
	for n = 0, N do -- each time it comes down the next one loses its stone
		local t, s = D.boom + per * n, list[n + 1]
		local z = LAST + step * (N - n)
		cue(t, { Sfx = if n == 0 or n == N then "LandingBoom" else "HitBoom", Opts = if n == 0 or n == N then { Volume = 0.9 } else { Volume = 0.45, Pitch = 0.8 + 0.05 * n }, Shake = { if n == 0 then 1.6 elseif n == N then 1.2 else 0.7, 0.4 }, Do = function()
			local at = world(if n == 0 then B.X else 0, 0, z)
			dust(at, 12, 22, 40, 15)
			if n == 0 then
				FX.Ring({ At = at, R0 = 14, R1 = 74, Sec = 0.6, H = 9, Color = w.accent })
				FX.Chunks({ At = at, N = 22, R = 24, Dir = V(0, 1, -0.4), Spread = 0.9, Speed = 52, Size = { 1, 4 }, Life = 1.3, G = 80, Near = 26, Colors = { STONE, ASLEEP, w.accent } })
			end
		end })
		if n > 0 then
			cue(t + 0.02, { Sfx = "RevealPop", Opts = { Pitch = 0.75 + 0.07 * n, Volume = 0.6 }, Do = function()
				wakes(w, s, V(-s.side * 0.2 * s.wide, 0.5 * s.tall, 0.5 * s.deep + 6), n / N)
			end })
			sound(t + 0.04, "HitGlass", { Volume = 0.3, Pitch = 0.8 + 0.05 * n })
			sound(t + 0.06, "RockDebris", { Volume = 0.3 })
			cue(t + 0.36, { Do = function()
				dust(s.cf.Position, 9, 24, 40, 18)
			end })
		end
	end
	sound(D.head + 0.1, "PetJoy", { Volume = 0.6 })
	sound(D.halt + 0.12, "HeelSkid", { Volume = 0.9, Pitch = 0.55 })
	sound(D.halt + 0.3, "Hush", { For = D.rise - D.halt - 0.3, To = 0.06 })
	cue(D.halt + 0.1, { Do = function()
		for _, x in { -14, 14 } do
			FX.Dust({ At = world(x, 1, LAST - 16), N = 10, R = 5, Out = 40, S0 = 4, S1 = 13, Life = 1.1, Color = WHITE:Lerp(w.accent, 0.15), Alpha = 0.5, Dir = V(0, 0.3, -1), Spread = 0.5 })
		end
		local dusk = kit.light(0.3)
		dusk.ClockTime = nil
		Sets.Look({ Light = dusk }, 0.5)
	end })
	sound(D.halt + 0.4, "PillowPat")
	lights(w, D, cue)
	for i, t in { D.open + 0.1, D.open + 0.2 } do -- his feet slip
		cue(t, { Sfx = if i == 1 then "HeelSkid" else nil, Opts = { Volume = 0.4, Pitch = 1.2 }, Do = function()
			FX.Dust({ At = me.Feet.Position, N = 5, R = 0.8, Out = 7, S0 = 0.5, S1 = 1.8, Life = 0.7, Color = WHITE, Alpha = 0.55, Dir = V(-1, 0.15, 0.4), Spread = 0.4 })
		end })
	end
	cue(D.hero + 0.12, { Do = function()
		FX.Burst("HallCheer", function()
			return FXKit.layers(R.confetti(36, w.accent, GOLD, 46), R.twinkles(12))
		end, me.Root.Position + V(0, 3, 0), w.accent, 1)
	end })
	sound(D.hero + 0.5, "MetalNod") -- the giant's arms
	sound(D.hero + 1.75, "MetalNod", { Pitch = 0.85 })

	-------- what he does, and the giant after him
	w.acts = { { 0, "cheer", TICKLE, 0.01 }, { D.wake + 0.1, "gasp", STARES, 0.3 }, { D.face + 0.3, "gasp", STARES, 0.2 }, { D.face + 0.62, "cheer", HELLO, 0.25 }, { D.blow, "gasp", ASTRIDE, 0.25 }, { D.air, "gasp", WHEE, 0.12 }, { D.sit, "gasp", ASTRIDE, 0.1 }, { D.leap, "cheer", WHEE, 0.2 }, { D.boom, "cheer", ASTRIDE, 0.15 },
		{ D.head - 0.1, "cheer", QUEEN, 0.1 }, { D.head + 0.95, "cheer", WHEE, 0.2 }, { D.head + 1.5, "gasp", ASTRIDE, 0.2 }, { D.halt + 0.12, "gasp", CLINGS, 0.2 }, { D.hush + 0.2, "gasp", STARES, 0.4 }, { D.open + 0.02, "gasp", LEANS, 0.08 }, { D.snap + 0.12, "cheer", FLEX, 0.3 }, { D.hero + 1.35, "cheer", FLEX2, 0.3 } }
	local track = {}
	for _, a in w.acts do
		table.insert(track, { a[1], a[2], a[4] })
	end
	w.copies = { { 0, {}, 0.1 }, { D.snap + 0.55, FLEX, 0.45 }, { D.hero + 1.75, { LArm = FLEX2.LArm, RArm = FLEX2.RArm, LElbow = FLEX2.LElbow, RElbow = FLEX2.RElbow, Neck = FLEX2.Neck }, 0.45 } }

	return {
		Length = D.Length, Settle = D.hero + 0.65, Shots = shots, Cues = cues, Track = track,
		Slow = { { At = D.open + 0.08, Speed = 0.25, For = 1, In = 0.06, Out = 0.12 } },
	}
end

local function rideStep(w, film, dt)
	local T, S, me, kit = film.T, w.Set, w.Me, w.kit
	local m = w.statues[1]
	local r = m.r
	stage(w, T >= D.hush, false)
	near(w, 330)
	hall(w, T, dt, D)

	-- the mount: the colour runs up it from the paws, part by part
	put(r, w.mount(T), r.turn)
	if T >= D.wake and not m.bare then
		m.bare = true
		for _, e in m.parts do
			if not e.bare then
				if T >= D.wake + 0.95 * clamp(e.y, 0, 1) then
					strip(e)
				else
					m.bare = false
				end
			end
		end
	end
	-- the others: the blow throws them up out of their stone, then they turn after him
	for n, s in w.statues do
		if n > 1 and (s.near or not s.r.base) then
			local v = smooth(span(T, s.at + 0.5, s.at + 0.9)) * 0.45 + smooth(span(T, s.at + 0.95, s.at + 1.35)) * 0.55
			local hop = 13 * bump(T, s.at, s.at + 0.36) + 6 * bump(T, s.at + 0.5, s.at + 0.9) + 6 * bump(T, s.at + 0.95, s.at + 1.35)
			local key = v + hop + (if T > s.at and T < D.hush then T else 0)
			if key ~= s.key then
				s.key = key
				local turn, sit = s.r.turn, bump(T, s.at + 0.34, s.at + 0.56) + 0.6 * bump(T, s.at + 0.88, s.at + 1.05)
				table.clear(turn)
				local base = s.cf * CF(0, hop - 3 * sit, 0) * ANG(0, pi - s.side * (s.yaw + (2.75 - s.yaw) * v), 0)
				legs(turn, 26 * sit, -52 * sit, -26 * sit, 52 * sit)
				for _, k in { "L", "R" } do
					turn["Ear" .. k] = X(1.6 * hop)
					turn["Wing" .. k], turn["Fin" .. k] = Z((if k == "L" then -1 else 1) * 3 * hop), Z((if k == "L" then -1 else 1) * 3 * hop)
				end
				if T > s.at + 0.2 then
					s.r.base = base
					gaze(s, me.Root.Position, dt, turn, 0.9)
				end
				put(s.r, base, turn)
			end
		end
	end

	-- the giant of gold does as he does
	local g = w.giant
	local bow = 5 * smooth(span(T, D.snap, D.hero + 0.3))
	if T >= D.snap or not g.now then
		golemPose(g, posed(w.copies, T), bow)
	end

	-- him
	local x = w.extra
	table.clear(x)
	local at = w.stands
	me.Flying, me.Grounded, me.Roll = false, true, 0
	local drop = V(0, -(if me.rig then me.rig.drop else 2), 0)
	if T < D.face then
		me.Feet = at.at
		local k = 1 - smooth(span(T, D.wake, D.wake + 0.12))
		x.LArm, x.RArm = V(0.22 * sin(T * 40) * k), V(0.22 * sin(T * 40 + 2.6) * k)
		x.Waist = V(0, 0.09 * sin(T * 20) * k)
		me.Look = if T < D.wake then nil else (w.headOf(T) * CF(w.seat)).Position
	elseif T < D.air then
		local u = span(T, D.blow, D.blow + 0.34)
		me.Feet = at.before.Rotation + at.before.Position:Lerp(at.sits, 1 - (1 - u) ^ 2) + V(0, 2.4 * sin(pi * u), 0)
		x.RootMove = drop * smooth(span(T, D.blow, D.blow + 0.3))
		x.RArm = V(0, 0, 0.3 * sin(T * 17) * bump(T, D.face + 0.6, D.blow))
		x.Root = V(0.35 * bump(T, D.blow, D.blow + 0.4))
		me.Look = nil
	else
		local h = w.headOf(T)
		local frame = h * CF(w.seat)
		local seatAt = frame.Position
		if T < D.sit then -- up before its face and down behind its brow, once head over heels
			local u = span(T, D.air, D.sit)
			local a, b = at.sits, seatAt
			local top = b.Y + 34
			local rise, fall = span(u, 0, 0.5), span(u, 0.5, 1)
			local y = if u < 0.5 then a.Y + (top - a.Y) * (1 - (1 - rise) ^ 2) else top + (b.Y - top) * fall ^ 2
			local over = smooth(span(u, 0.34, 0.9))
			local p = V(a.X + (b.X - a.X) * over, y, a.Z + (b.Z - a.Z) * over + 6 * (1 - over) * rise)
			local spin = 2 * pi * smooth(u)
			me.Grounded = false
			me.Feet = CF(p + V(0, me.StandY, 0)) * ANG(spin, 0, 0) * CF(0, -me.StandY, 0) * at.before.Rotation
			x.LLeg, x.RLeg = V(0.5 * sin(T * 18)), V(-0.5 * sin(T * 18))
			me.Look = nil
		else
			-- it lifts him off his seat at the top of every leap; he keeps more upright than its head
			local q = if T > D.boom and T < D.halt then ((T - D.boom) / ((D.halt - D.boom) / (#w.statues - 1))) % 1 else 0
			local air = if T < D.leap then 1.2 * bump(T, D.sit + 0.05, D.sit + 0.3) elseif T < D.boom then 4 * bump(T, D.leap + 0.1, D.boom + 0.05) else 3.2 * bump(q, 0.45, 1)
			local fwd = -frame.LookVector -- its face looks down the hall
			local look = frame.LookVector
			local up = frame.UpVector:Lerp(V(0, 1, 0), 0.6).Unit
			local face = CFrame.lookAt(V(), (look - up * look:Dot(up)).Unit, up)
			local slide = smooth(span(T, D.halt + 0.08, D.halt + 0.42)) -- to its brow, and there he stays
			seatAt = seatAt:Lerp(h * w.brow, slide) + up * (1.2 + 0.4 * math.max(0, w.brow.Y - w.seat.Y)) * sin(pi * slide)
			if w.top ~= w.brow then
				local u = smooth(span(T, D.hush + 0.3, D.hush + 0.8))
				seatAt = seatAt:Lerp(h * w.top, u) + V(0, 4 * sin(pi * u), 0)
			end
			-- the wind of the great wings: he leans into it with all he has and his feet slip all the same; it stops, and he nearly falls on his nose
			local wind = smooth(span(T, D.open + 0.02, D.open + 0.1)) * (1 - smooth(span(T, D.snap - 0.03, D.snap + 0.13)))
			local round = rad(70) * smooth(span(T, D.open, D.open + 0.09)) + rad(110) * smooth(span(T, D.snap + 0.1, D.snap + 0.38))
			seatAt += V(1, 0, -0.3) * (1.2 - 2.4 * span(T, D.open + 0.08, D.snap)) * wind + V(0, 0.35 * wind, 0)
			me.Feet = (face + seatAt + up * air) * ANG(0, -round, 0) * ANG(-rad((46 + 3 * sin(T * 70)) * wind + 34 * bump(T, D.snap - 0.05, D.snap + 0.17)), 0, 0)
			local sits = if T < D.hush then 1 else 0
			x.RootMove = drop * sits
			if T >= D.head - 0.1 and T < D.halt then
				x.RElbow = V(0, 0.5 * sin(T * 9) * (1 - smooth(span(T, D.head + 0.9, D.head + 1))), 0)
			end
			me.Look = nil
			if T >= D.head + 0.35 and T < D.head + 0.8 then
				me.Look = w.Space * V(m.side * 60, 100, me.Root.Position.Z - w.Space.Z - 20)
			elseif T >= D.head + 1.5 and T < D.halt then
				me.Look = w.Space * V(-m.side * 60, 100, me.Root.Position.Z - w.Space.Z - 14)
			elseif T >= D.hush and T < D.open then
				me.Look = w.giant.back.Position + V(0, 26 * smooth(span(T, D.rise, D.open)), 0)
			end
		end
	end
	w.kit.own(x, w.acts, T)
	me.Extra = x
	me:Mode(if T < D.air then "ride" elseif T < D.sit then "shake" elseif T < D.open then (if w.top ~= w.brow and T > D.hush + 0.25 and T < D.hush + 0.85 then "hop" else "ride") elseif T < D.snap + 0.05 then "freefall" else "hop")

	-- his light, and the one on the gold
	S.light.Color = Sets.Warm(WHITE:Lerp(w.accent, 0.3)):Lerp(GOLD, span(T, D.rise, D.open))
	local p = me.Root.Position
	S.light.Brightness, S.light.Parent.Position = (if T < D.face then 0.4 elseif T >= D.hush then 0.4 + 0.1 * span(T, D.rise, D.hero) else 0.45) + 0.5 * w.flash, p + (if T >= D.snap then V(4, 9, 10) else V(0, 8, 7 * (if T < D.leap then 1 else -1)))
	S.gilt.Color, S.gilt.Brightness = GOLD, 0.95 * span(T, D.open, D.snap)
	S.gilt.Parent.Position = w.Space * V(26, 128, kit.ROUND.Z + 44)
end

------------------------------------------------------------------------------------------------------------ way 3: the relay

local P = { peep = 1.65, hit = 2.9, catch = 10.35, hush = 10.35, rise = 11.05, open = 12, snap = 12.3, hero = 12.65, Length = 15.55 }
local GAME = 5.5 -- from the first stroke to the last one

local NYAH = { Root = V(-8), Waist = V(-10), Neck = V(12), LArm = V(90, 0, -95), RArm = V(90, 0, 95), LElbow = V(138), RElbow = V(138), LLeg = V(14, 0, -12), RLeg = V(-8, 0, 12), LKnee = V(-34), RKnee = V(-22) }
local RUMP = { Root = V(-34), Waist = V(-22), Neck = V(46), LArm = V(34, 0, -34), RArm = V(34, 0, 34), LElbow = V(66), RElbow = V(66), LLeg = V(42, 0, -10), RLeg = V(42, 0, 10), LKnee = V(-30), RKnee = V(-30) }
local FROZEN = { Root = V(2), Waist = V(4), Neck = V(4), LArm = V(8, 0, -44), RArm = V(8, 0, 44), LElbow = V(72), RElbow = V(72), LLeg = V(2, 0, -3), RLeg = V(2, 0, 3), LKnee = V(-4), RKnee = V(-4) }
local STAR = { Waist = V(4), Neck = V(6), LArm = V(0, 0, -118), RArm = V(0, 0, 118), LElbow = V(4), RElbow = V(4), LLeg = V(0, 0, -40), RLeg = V(0, 0, 40), LKnee = V(-4), RKnee = V(-4) }
local RUNS = { Waist = V(-10), Neck = V(8), LArm = V(0, 0, -8), RArm = V(0, 0, 8), LElbow = V(92), RElbow = V(92), LLeg = V(30), RLeg = V(30), LKnee = V(-62), RKnee = V(-62) }
local PLANK = { Waist = V(-4), Neck = V(20), LArm = V(-8, 0, -4), RArm = V(-8, 0, 4), LElbow = V(2), RElbow = V(2), LLeg = V(0, 0, -2), RLeg = V(0, 0, 2) }
local TWIRL = { Waist = V(2), Neck = V(-2), LArm = V(60, 0, -34), RArm = V(60, 0, 34), LElbow = V(76), RElbow = V(76), LLeg = V(0, 0, -1), RLeg = V(62, 0, 34), LKnee = V(-2), RKnee = V(-112) }
local WHIRL = { Waist = V(4), Neck = V(0, 0, 14), LArm = V(0, 0, -92), RArm = V(0, 0, 92), LElbow = V(6), RElbow = V(6), LLeg = V(0, 0, -1), RLeg = V(40, 0, 52), LKnee = V(-2), RKnee = V(-70) }
local LIMP = { Root = V(-10), Waist = V(-30), Neck = V(-24, 0, 16), LArm = V(48, 0, -14), RArm = V(30, 0, 18), LElbow = V(12), RElbow = V(20), LLeg = V(26, 0, -10), RLeg = V(48, 0, 12), LKnee = V(-30), RKnee = V(-52) }
local BORED = { Waist = V(0, 0, 10), Neck = V(4, 0, 14), LArm = V(18, 0, -30), RArm = V(90, 0, 116), LElbow = V(40), RElbow = V(128), LLeg = V(48, 0, -4), RLeg = V(4), LKnee = V(-64), RKnee = V(-8) }
local TUCK = { Waist = V(-34), Neck = V(-14), LArm = V(74, 0, 6), RArm = V(74, 0, -6), LElbow = V(52), RElbow = V(52), LLeg = V(122, 0, -6), RLeg = V(122, 0, 6), LKnee = V(-128), RKnee = V(-128) }
local TADA = { Waist = V(8), Neck = V(6), LArm = V(20, 0, -128), RArm = V(20, 0, 128), LElbow = V(14), RElbow = V(14), LLeg = V(66, 0, -12), RLeg = V(-12, 0, 14), LKnee = V(-86), RKnee = V(-24) }
local FLAPS = { Root = V(-22), Waist = V(-10), Neck = V(6), LArm = V(0, 0, -92), RArm = V(0, 0, 92), LElbow = V(16), RElbow = V(16), LLeg = V(30, 0, -14), RLeg = V(30, 0, 14), LKnee = V(-60), RKnee = V(-60) }
local PLOP = { Waist = V(10), Neck = V(-10, 0, 10), LArm = V(-34, 0, -30), RArm = V(-34, 0, 30), LElbow = V(8), RElbow = V(8), LLeg = V(88, 0, -26), RLeg = V(88, 0, 26), LKnee = V(-8), RKnee = V(-8) }
local WHERE = { Waist = V(-10), Neck = V(4), LArm = V(30, 0, -18), RArm = V(30, 0, 18), LElbow = V(50), RElbow = V(50), LLeg = V(88, 0, -20), RLeg = V(88, 0, 20), LKnee = V(-20), RKnee = V(-20) }
local HOTFEET = { Root = V(-6), Waist = V(-16), Neck = V(-22), LArm = V(20, 0, -52), RArm = V(20, 0, 52), LElbow = V(30), RElbow = V(30), LLeg = V(24, 0, -8), RLeg = V(24, 0, 8), LKnee = V(-40), RKnee = V(-40) }
local SMALL = { Root = V(10), Waist = V(12), Neck = V(24), LArm = V(118, 0, -26), RArm = V(118, 0, 26), LElbow = V(26), RElbow = V(26), LLeg = V(-6, 0, -8), RLeg = V(10, 0, 8), LKnee = V(-6), RKnee = V(-16) }
local JOY = { Waist = V(8), Neck = V(10), LArm = V(0, 0, -146), RArm = V(0, 0, 146), LElbow = V(8), RElbow = V(8), LLeg = V(18, 0, -44), RLeg = V(18, 0, 44), LKnee = V(-18), RKnee = V(-18) }
-- the last one: a hand held out before it, palm up; it gives when he drops into it; and it throws
local PALM = { LArm = V(52, 0, -4), LElbow = V(40, 0, 10), RArm = V(-4, 0, 8), RElbow = V(16) }
local GIVES = { LArm = V(38, 0, -4), LElbow = V(50, 0, 10), RArm = V(-10, 0, 10), RElbow = V(20) }
local THROWS = { LArm = V(66, 0, -4), LElbow = V(58, 0, 8), RArm = V(10, 0, 30), RElbow = V(30) }
-- the same, held higher: at the end he plays over the words
local HIGH = { LArm = V(75, 0, -4), LElbow = V(17, 0, 10), RArm = V(-4, 0, 8), RElbow = V(16) }
local GIVES2 = { LArm = V(72.5, 0, -4), LElbow = V(19, 0, 10), RArm = V(-10, 0, 10), RElbow = V(20) }
local THROWS2 = { LArm = V(84, 0, -4), LElbow = V(42, 0, 8), RArm = V(10, 0, 30), RElbow = V(30) }

-- a free place on the backs that carry a crest, a crown or an aerial, in studs of the pet as it is
local BACK = { IcefallKoi = V(0, 1.5, -1.55), CrystalWhale = V(0, 2.84, -1.95), CloudSlime = V(0, 2.62, -0.52), OrbitDrone = V(0, 2.56, -0.62), VortexOctopus = V(0, 3.82, -0.3), SaucerSquid = V(0, 5.95, -2.1) }
local TIP = { SkyUnicorn = V(0.05, 4.75, -1.68) } -- where there is a horn he spins on that

-- stands a statue across the hall, its nose to the middle, its tail out between two columns, as big as fits
local function across(w, s, i, side)
	local r = rig(s.m)
	local _, ext = s.m:GetBoundingBox()
	local function fits(k, x)
		for _, e in r.list do
			for n = 0, 7 do
				local q = (e.off * V((n % 2 - 0.5) * e.size.X, (n // 2 % 2 - 0.5) * e.size.Y, (n // 4 - 0.5) * e.size.Z)) * k
				local a, b = x + q.Z, math.abs(q.X)
				if a < 21 or (a - 126) ^ 2 + (b - 42) ^ 2 < 380 then
					return false
				end
			end
		end
		return true
	end
	local k, x = 1, 74
	while k > 0.7 and not fits(k, x) do
		if x > 64 then
			x -= 5
		else
			k, x = k - 0.06, 74
		end
	end
	stand(w, s, i, side, k * ext.X, x, pi / 2)
end

-- the end of a limb that swings forward: where it meets him, and which side of it looks up then
local function limb(r, name)
	local root = r.by[name]
	if not root then
		return nil
	end
	local tip = root
	for _, e in r.list do
		if e.top == root and (e.off.Position - root.j).Magnitude > (tip.off.Position - root.j).Magnitude then
			tip = e
		end
	end
	local function half(n)
		local o, z = tip.off, tip.size
		return (math.abs(o.RightVector:Dot(n)) * z.X + math.abs(o.UpVector:Dot(n)) * z.Y + math.abs(o.LookVector:Dot(n)) * z.Z) / 2
	end
	local dir = (tip.off.Position - root.j).Unit
	local out = V(0, 0, -1) + dir * dir.Z
	out = if out.Magnitude > 0.3 then out.Unit else V(0, 1, 0)
	local flat = string.find(name, "Wing") ~= nil
	if flat then -- a wing slaps with its inner side
		out = V(if name == "WingL" then 1 else -1, 0, 0)
	end
	local far = tip.off.Position + dir * math.max(half(dir) - 5, 0)
	return { name = name, e = tip, at = far + out * half(out), n = out, flat = flat, rest = math.deg(math.atan2(-dir.Z, -dir.Y)), long = (far - root.j).Magnitude, slant = math.abs(dir.X) }
end

local function lowest(r, base)
	local y = 1e9
	for _, e in r.list do
		local c = base * e.d * e.off
		y = math.min(y, c.Y - (math.abs(c.RightVector.Y) * e.size.X + math.abs(c.UpVector.Y) * e.size.Y + math.abs(c.LookVector.Y) * e.size.Z) / 2)
	end
	return y
end

-- how this animal plays: with a paw or an arm that comes out from under its chin, else with its head, else he bounces on its back.
-- pose(u) = where it stands u seconds after the stroke, its limbs turned; meet(u) = the point of it that has him, and which way is up there
local function player(w, s, hold)
	local r, side = s.r, s.side
	local turn, head, four = r.turn, r.by.Head, r.four
	local stands, floor = s.cf * ANG(0, pi - side * s.yaw, 0), s.cf.Position.Y
	local p = { rise = 0, lift = 0, shift = 0, chin = 10, hold = hold or 0, touch = 0.05, off = if hold then 0.1 else 0.07 }

	local function wings(deg)
		for _, k in { "L", "R" } do
			local d = if k == "L" then -deg else deg
			turn["Wing" .. k], turn["Fin" .. k], turn["Ear" .. k] = Z(d), Z(d), X(0.6 * deg)
		end
	end
	local function paw(u) -- stands up on its hind legs and strikes with the paw on the side he comes from
		local l = p.limb
		local up = smooth(span(u, -0.85, -0.3)) * (1 - smooth(span(u, 0.34, 0.74)))
		local a, land = p.rise * up, bump(u, 0.68, 0.95)
		table.clear(turn)
		if four then
			legs(turn, (46 - p.rise) * up + 24 * land, -34 * up - 48 * land, -a, 0)
		else
			turn.LegL, turn.LegR = X(14 * land), X(-14 * land)
		end
		turn[if l.name == "ArmL" then "ArmR" elseif l.name == "ArmR" then "ArmL" else ""] = X(34 * up)
		if l.flat then -- a forehand
			turn[l.name] = ANG(0, rad(side * marks(u, { -0.75, 0, -0.17, 74, 0.13, -26, 0.45, -18, 0.74, 0 })), 0) * X(marks(u, { -0.75, l.rest, -0.17, 62, 0.13, 102, 0.42, 96, 0.74, l.rest }) - l.rest - a)
		else -- from below, and on past its nose
			turn[l.name] = ANG(0, rad(side * marks(u, { -0.75, 0, -0.17, 24, 0.13, -34, 0.45, -18, 0.74, 0 })), 0) * X(marks(u, { -0.75, l.rest, -0.17, -10, 0.13, 150, 0.42, 122, 0.74, l.rest }) - l.rest - a)
		end
		if l.e.p.Name ~= l.name then
			turn[l.e.p.Name] = X(marks(u, { -0.75, 0, -0.2, -44, 0.01, 0 }))
		end
		turn.Head = X(p.chin * up - 0.7 * a + 10 * bump(u, -0.2, 0.5))
		if not l.flat then
			wings(16 * up)
		end
		return stands * CF(0, p.lift * up - 3 * land, -p.shift * up) * ANG(0, rad(side * marks(u, { -0.75, 0, -0.17, 8, 0.13, -12, 0.74, 0 })), 0) * tilt(r, a)
	end
	local function nod(u, from) -- a header
		local dip = marks(u, { from or -0.8, 0, -0.18, 1, 0.1, -1.1, 0.45, -0.3, 0.85, 0 })
		local c = marks(u, { from or -0.8, 0, -0.18, 1, 0, 0 }) + 0.7 * bump(u, 0.36, 0.66)
		table.clear(turn)
		legs(turn, 30 * c, -60 * c, -30 * c, 60 * c)
		turn.Head = ANG(0, rad(side * marks(u, { from or -0.8, 0, -0.18, 12, 0.12, -16, 0.5, 0 })), 0) * X(-24 * dip)
		wings(30 * bump(u, -0.1, 0.4))
		return stands * CF(0, 9 * bump(u, -0.05, 0.4) - (if four then 6 else 3) * c, -p.shift * (if from then 1 else smooth(span(u, -0.8, -0.3)) * (1 - smooth(span(u, 0.4, 0.9))))) * tilt(r, -7 * dip)
	end
	local function spins(u) -- he comes down on it; it balances him, then up again
		if u > hold - 0.34 then
			return nod(u - hold, -0.34)
		end
		local c, on = 0.8 * bump(u, -0.06, 0.26), smooth(span(u, 0.05, 0.3)) * (1 - smooth(span(u, hold - 0.5, hold - 0.34)))
		table.clear(turn)
		legs(turn, 30 * c, -60 * c, -30 * c, 60 * c)
		turn.Head = ANG(rad(2.4 * sin(13 * u) * on), 0, rad(3 * cos(13 * u) * on))
		wings(8 * on * sin(13 * u))
		return stands * CF(0, -6 * c, -p.shift * smooth(span(u, -0.8, -0.3)))
	end
	local function back(u) -- no head, no paw: he lands on its back
		table.clear(turn)
		wings(26 * bump(u, -0.05, 0.5))
		turn.Tail = X(-14 * bump(u, -0.1, 0.4))
		return stands * CF(0, marks(u, { -0.12, 0, 0.01, -9, 0.15, 11, 0.52, 0 }), 0) * tilt(r, marks(u, { -0.5, 0, -0.1, 7, 0.14, -8, 0.5, 0 }))
	end

	function p.meet(u)
		local base = p.pose(u)
		bend(r, turn)
		local d = base * p.e.d
		return d * p.at, d:VectorToWorldSpace(p.n)
	end
	local function takes(kind, pose, e, at, n)
		p.kind, p.pose, p.e, p.at, p.n = kind, pose, e, at, n
	end
	local function reach() -- so far that it meets him over the edge of the middle
		p.shift = 0
		p.shift = clamp(math.abs(p.meet(hold or 0).X - w.Space.X) - 32, -8, 26)
	end

	-- does it come out from under the chin?
	local function free(l)
		p.limb, p.rise, p.lift, p.shift = l, if four then 52 else 8, 0, 0
		takes("paw", paw, l.e, l.at, l.n)
		local base
		while true do -- as high on its hind legs as its rump lets it
			base = paw(0)
			bend(r, turn)
			if p.rise <= 20 or lowest(r, base) > floor - 4 then
				break
			end
			p.rise -= 8
		end
		p.lift = math.max(0, floor - lowest(r, base))
		for chin = 10, 34, 12 do -- it throws its head back for it
			p.chin = chin
			local c = p.meet(0)
			local z, y = 1e9, 1e9
			for n = 0, if head then 7 else -1 do
				local q = s.cf * ANG(0, pi - side * s.yaw, 0) * CF(0, p.lift, 0) * tilt(r, p.rise) * head.d * head.off * V((n % 2 - 0.5) * head.size.X, (n // 2 % 2 - 0.5) * head.size.Y, (n // 4 - 0.5) * head.size.Z)
				z, y = math.min(z, side * q.X), math.min(y, q.Y)
			end
			p.over, p.gap = side * c.X - z, y - c.Y
			if p.gap > 4 + 0.35 * math.max(p.over, 0) then
				return true
			end
		end
		return p.over < 2
	end
	if not hold then
		for _, name in { if four then "LegF" else "Arm", "Arm", "Wing" } do
			local l = limb(r, name .. (if side > 0 then "L" else "R"))
			if l and l.slant < 0.6 and l.long > 11 and free(l) then
				break
			end
			p.kind = nil
		end
	end
	if not p.kind and head then
		local own = SEAT[s.def.Id]
		local at = if own then (hold and TIP[s.def.Id] or own[1]) * s.m:GetScale() else V(head.off.X, head.off.Y + 0.46 * head.size.Y, head.off.Z - 0.12 * head.size.Z)
		p.rise, p.lift, p.shift = 0, 0, 0
		takes("head", if hold then spins else nod, head, at, V(0, 1, 0))
	elseif not p.kind then
		local b = r.by.Body or r.list[1]
		p.touch, p.off = 0.1, 0.12
		local spot = BACK[s.def.Id]
		takes("back", back, b, if spot then spot * s.m:GetScale() else b.off.Position + V(0, 0.48 * b.size.Y, -0.12 * b.size.Z), V(0, 1, 0))
	end
	if p.kind ~= "back" then
		reach()
	end
	return p
end

-- the first one, whom he teased: it draws its head back and flicks him away with its nose
local function flick(s)
	local r, side = s.r, s.side
	local turn, stands = r.turn, s.cf * ANG(0, pi - side * s.yaw, 0)
	return function(u)
		local dip = marks(u, { -0.5, 0, -0.16, 1, 0.1, -1.1, 0.5, -0.3, 0.9, 0 })
		local c = marks(u, { -0.5, 0, -0.16, 1, 0, 0 })
		table.clear(turn)
		legs(turn, 24 * c, -48 * c, -24 * c, 48 * c)
		turn.Head = X(-20 * dip)
		return stands * CF(0, -5 * c, marks(u, { -0.5, 0, -0.16, 9, 0.08, -10, 0.6, 0 })) * tilt(r, -6 * dip)
	end
end

local function relay(w, kit)
	local S, me, FX, st, g = w.Set, w.Me, w.FX, w.St, w.giant
	local list, M, first = w.statues, #w.statues, w.statues[1].i
	-- who does what: a head one can stand on spins him, the biggest face is teased
	local function pick(score)
		local best, much
		for n, s in list do
			local h = s.m:FindFirstChild("Head", true)
			local v = if h then score(s, h) else 0
			if not much or v > much then
				best, much = n, v
			end
		end
		return table.remove(list, best)
	end
	local j = M - 3
	local spinner = pick(function(s, h)
		return if SEAT[s.def.Id] then 1e6 else h.Size.X
	end)
	table.insert(list, 1, pick(function(_, h)
		return h.Size.X * h.Size.Y / h.Size.Z
	end))
	table.insert(list, j, spinner)
	local hold = if M > 7 then 0.7 else 0.8
	local per = (GAME - hold) / (M - 1)
	for n, s in list do
		across(w, s, first + n - 1, if (first + n) % 2 == 0 then -1 else 1)
		s.t = P.hit + per * (n - 1) + (if n > j then hold else 0)
		s.at = if n == 1 then P.peep else s.t - 0.95
		s.play, s.glow = player(w, s, if n == j then hold else nil), 1.2
	end
	local one = list[1]
	one.slow, one.eyesAt, one.play.hold, one.play.pose = true, P.peep + 0.1, 0, flick(one)

	local function set(p)
		return w.Space:PointToObjectSpace(p)
	end
	local function world(x, y, z)
		return w.Space * V(x, y, z)
	end
	-- before its face
	local h = one.r.by.Head or one.r.list[1]
	local face = one.cf * ANG(0, pi - one.side * one.yaw, 0) * h.off
	local out, gate = face.LookVector, V(0, 0, 1) -- from its face to the middle; to the side of the gate
	local H1 = set(face * V(0, 0.06 * h.size.Y, -h.size.Z / 2 - 8.5))

	-- the last one's hand
	w.copies = { { 0, PALM, 0.1 }, { P.catch - 0.02, GIVES, 0.12 }, { P.catch + 0.16, PALM, 0.3 } }
	local throws = { { P.hero - 0.1, 1.05, 14 }, { P.hero + 1.35, 1.1, 10.5 }, { P.hero + 2.85, 1, 10.5 } } -- second, how long, how high
	for i, t in throws do
		table.insert(w.copies, { t[1] - 0.36, if i == 1 then GIVES else GIVES2, 0.2 })
		table.insert(w.copies, { t[1] - 0.15, THROWS2, 0.16 })
		table.insert(w.copies, { t[1] + 0.2, HIGH, 0.4 })
	end
	local hand
	for _, e in g.list do
		if e.arm == "LArm" and e.p.Transparency < 1 and (not hand or e.rest.Y < hand.rest.Y) then
			hand = e
		end
	end
	local function palm(T)
		local t = hand and golemArms(g, posed(w.copies, T))[hand.fore or hand.arm]
		return set(g.base * (if t then t * (hand.rest.Position - V(0, 0, hand.p.Size.Z / 2)) else V(0, 0.8 * kit.TALL, -34)))
	end

	-- his way: on a paw, through the air to the next, at the end up and down over the hands
	local tall = me.StandY
	local function has(n, u)
		if n == 1 then
			return H1
		end
		local p = list[n].play
		local at, up = p.meet(u)
		return set(at) + (if p.hold > 0 then V(0, tall, 0) else up * 2.6)
	end
	local flights = {}
	for n = 1, M do
		local s, to = list[n], list[n + 1]
		local a, b = s.t + s.play.hold + (if n == 1 then 0.02 else s.play.off), if to then to.t - to.play.touch else P.catch
		table.insert(flights, { a, b, has(n, a - s.t), if to then has(n + 1, b - to.t) else palm(b) + V(0, tall, 0), if n == j then 30 elseif to then 13 + 5 * (n % 3) else 172, s.side }) -- the last one throws him high over the ring of the temple
	end
	for _, t in throws do
		local b = t[1] + t[2]
		table.insert(flights, { t[1], b, palm(t[1]) + V(0, tall, 0), palm(b) + V(0, tall, 0), t[3] })
	end
	local function where(T)
		if T < flights[1][1] then
			return H1 + V(0, 0.45 * sin(T * 4) * (1 - span(T, 2, 2.3)), 0), 0, 0
		end
		for i = #flights, 1, -1 do
			local f = flights[i]
			if T >= f[1] then
				if T <= f[2] then
					local u = (T - f[1]) / (f[2] - f[1])
					return f[3]:Lerp(f[4], u) + V(-34 * (f[6] or 0) * u * (1 - u) ^ 2, 4 * f[5] * u * (1 - u), 0), i, u -- off to the middle first, clear of its chin
				end
				return if i < M then has(i + 1, T - list[i + 1].t) else palm(T) + V(0, tall, 0), i, 1
			end
		end
	end
	w.where, w.flights = where, flights

	-- the lens: one picture from the first to the last. Where it wants to be is told by marks round him, then smoothed over a third of a second
	local a1, a2 = out, gate
	local function round(deg, far, up)
		return H1 + (a1 * cos(rad(deg)) + a2 * sin(rad(deg))) * far + V(0, up, 0)
	end
	local off = { P.hit + 0.2, V(0, -5, 17) }
	local function o(t, x, y, z)
		table.insert(off, t)
		table.insert(off, V(x, y, z))
	end
	local on = palm(P.open) -- the palm
	for n = 2, M do -- near while he flies, farther off when one plays him: that one is a hundred studs tall
		local s = list[n]
		local k, half = -s.side, s.t - 0.5 * per
		local top = s.play.kind ~= "paw" -- on top of a head one sees him from level with it, at a paw from below
		if n < j then
			o(half, k * 5, -7, 14)
			o(s.t, k * 34, if top then 5 else -14, 27)
		elseif n == j then -- the face with him on top; then round him to the other side
			o(half, k * 9, -7, 15)
			o(s.t, k * 64, -17, 13)
			o(s.t + 0.42 * hold, k * 42, -1, 4)
			o(s.t + 0.72 * hold, k * 18, 12, -8)
			o(s.t + hold + 0.1, k * 14, 22, -12)
		elseif n < M then
			o(half, k * 4, -4, -15)
			o(s.t, k * 32, if top then 6 else -8, -28)
		else -- under it
			o(half, k * 9, 22, 3)
			o(s.t, k * 34, if top then 3 else -11, 28)
			o(s.t + 0.45, k * 11, -8, 17)
			o(s.t + 0.93, k * 5, 10, 12)
			o(P.catch - 0.3, k * 5, 14, 17)
		end
	end
	o(P.catch + 0.15, -9, 12, 27)
	o(P.catch + 0.6, 4, 2, 12.5)
	o(P.rise + 0.12, 5, 1.5, 12.5)
	-- from there on its own way: far out for the light and the wings, in again when it throws him, up to where he comes to
	local own = { P.rise + 0.12, on + V(5, 1.5 + tall, 12.5), P.open - 0.05, V(on.X - 12, on.Y + 5, -722), P.snap + 0.1, V(on.X - 12, on.Y + 8, -724), P.hero + 0.3, V(on.X - 3, on.Y + 17, on.Z + 60), P.hero + 1.9, V(on.X - 4, on.Y + 24, on.Z + 44) }
	local sees = { P.rise + 0.12, on + V(0, tall, 0), P.open - 0.05, V(5, on.Y + 8, kit.ROUND.Z + 20), P.snap + 0.1, V(5, on.Y + 12, kit.ROUND.Z + 20), P.hero + 0.3, V(on.X - 9, on.Y + 10, on.Z - 4), P.hero + 1.9, V(on.X - 11, on.Y + 6, on.Z - 11) }
	local lean = { list[M].t + 0.35, V(), list[M].t + 0.9, V(-list[M].side * 4, -3, -3), P.catch - 0.4, V(0, -6, -2), P.catch + 0.2, V(0, 3, 0), P.catch + 0.6, V() }
	local function wants(T)
		local p, i = where(T)
		if T < P.hit + 0.12 then
			return round(marks(T, { 0, 76, 0.8, 52, 1.55, 8, 2.35, -8, 2.92, -46 }), marks(T, { 0, 31, 0.8, 22, 1.55, 15, 2.35, 13.5, 2.92, 22 }), marks(T, { 0, -3, 1.55, -0.5, 2.3, 0.5, 2.92, -6 })), H1:Lerp(set(face.Position), marks(T, { 0, 0.42, 1.55, 0.2, 2.92, 0.3 }))
		end
		local e, l = p + marks(T, off), p
		-- it looks past him at the one that plays
		for _, s in list do
			local k = (if s.play.kind == "paw" then 0.3 else 0.14) * (if s.play.hold > 0 then bump(T, s.t - 0.6, s.t + 0.5) else bump(T, s.t - 0.45, s.t + 0.35))
			if k > 0 and s ~= one then
				local b = s.r.by.Head or s.r.by.Body or s.r.list[1]
				l = l:Lerp(set(s.cf * ANG(0, pi - s.side * s.yaw, 0) * b.off.Position), k)
			end
		end
		if T > P.rise + 0.12 then
			return marks(T, own), marks(T, sees)
		end
		local d = l - p -- but never so far that he leaves the picture
		return e, p + d * math.min(1, 0.24 * (e - p).Magnitude / math.max(d.Magnitude, 0.01)) + marks(T, lean)
	end
	local RATE = 60
	local ats, ons, N = {}, {}, math.ceil(P.Length * RATE) + 2
	for i = 1, N do
		ats[i], ons[i] = wants((i - 1) / RATE)
	end
	local function soft(list2, half)
		for _ = 1, 2 do
			local sum, n, new = V(), 0, {}
			for i = 1, half do
				sum, n = sum + list2[i], n + 1
			end
			for i = 1, N do
				if list2[i + half] then
					sum, n = sum + list2[i + half], n + 1
				end
				if list2[i - half - 1] then
					sum, n = sum - list2[i - half - 1], n - 1
				end
				new[i] = sum / n
			end
			list2 = new
		end
		return list2
	end
	ats, ons = soft(ats, 10), soft(ons, 4)
	local function read(l)
		return function()
			local i = clamp(w.Film.T, 0, P.Length) * RATE + 1
			local n = math.floor(i)
			return w.Space * l[n]:Lerp(l[n + 1] or l[n], i - n)
		end
	end
	local at, look = read(ats), read(ons)
	w.lens = at

	local shots, cues = {}, {}
	local function cue(t, c)
		c.At = t
		table.insert(cues, c)
	end
	local function sound(t, key, opts)
		cue(t, { Sfx = key, Opts = opts })
	end
	local function dust(p, n, rr, far, size, alpha)
		FX.Dust({ At = p, N = n, R = rr, Out = far, S0 = size * 0.3, S1 = size, Life = 1.1, Color = WHITE:Lerp(w.accent, 0.15), Alpha = alpha or 0.5 })
	end

	-------- the pictures: all of them the same lens on its one way
	local mid = list[j].t
	for _, q in { { 0, { 26, 23 } }, { P.hit, { 21, 20 } }, { mid, { 20, 22 } }, { mid + hold, { 21, 20 } }, { list[M].t, { 20, 24 } }, { P.catch, { 24, 26 } }, { P.open, { 25, 23 } } } do
		table.insert(shots, { At = q[1], Cam = at, Look = look, Mm = q[2], Hand = 0.2 })
	end
	shots[1].Grade = { Tint = Color3.fromRGB(222, 224, 255), Contrast = 0.12, Saturation = 0, In = 0.1 }
	shots[6].Grade = { Tint = Color3.fromRGB(255, 244, 222), Contrast = 0.12, Saturation = 0.1, In = 0.8 }

	-------- what happens
	sound(0, "BedTemple")
	sound(0, "CueWonder", { Land = P.open })
	sound(0.35, "LeafGiggle", { Pitch = 0.62 })
	sound(1.15, "LeafGiggle", { Pitch = 0.7 })
	cue(P.peep, { Sfx = "EyeOpen", Do = function()
		Sets.Look({ Light = kit.light(0.12, true) }, 0.3)
	end })
	local crown = set(face * V(0, 0.4 * h.size.Y, -0.3 * h.size.Z))
	for i, t in { P.peep + 0.1, P.peep + 0.45, P.peep + 0.75 } do
		cue(t, { Sfx = if i == 1 then "MarbleCrack" else "HitGlass", Opts = { Volume = if i == 1 then 0.8 else 0.3, Pitch = 0.8 + 0.1 * i }, Do = function()
			FX.Chunks({ At = w.Space * (crown + V(0, -3 * i, 0)), N = 6 + 5 * i, R = 0.36 * h.size.X, Dir = out * 0.4, Spread = 0.8, Speed = 12 + 5 * i, Size = { 0.5, 1.4 * i }, Life = 1.2, G = 70, Near = 8, Colors = SHELL })
			w.flash = 0.4
		end })
	end
	sound(P.peep + 0.42, "Hush", { For = 0.55, To = 0.1 })
	sound(2.42, "StoneTurn", { Volume = 0.5, Pitch = 1.3 })
	sound(P.hit - 0.34, "BreathIn", { Pitch = 0.7 })
	for n, s in list do
		local p, last = s.play, n == M
		if n > 1 then
			cue(s.at, { Sfx = "RevealPop", Opts = { Pitch = 0.75 + 0.06 * n, Volume = 0.55 }, Do = function()
				wakes(w, s, V(-s.side * (0.5 * s.deep + 4), 0.55 * s.tall, 8), n / M)
			end })
			sound(s.at + 0.03, "HitGlass", { Volume = 0.26, Pitch = 0.8 + 0.05 * n })
			sound(s.at + 0.05, "RockDebris", { Volume = 0.26 })
		end
		local t = s.t + p.hold
		cue(t, { Sfx = if n == 1 or last then "HitBoom" else "Whack", Opts = { Volume = if n == 1 then 0.8 elseif last then 0.9 else 0.6, Pitch = 0.8 + 0.05 * n }, Shake = { if n == 1 or last then 1.1 else 0.55, 0.3 }, Do = function()
			local q = w.Space * where(t)
			dust(q, 9, 2.5, 20, 5.5, 0.6)
			FX.Chunks({ At = q, N = 9, R = 2, Dir = V(0, 0.4, 0), Spread = 1.6, Speed = 34, Size = { 0.4, 1.1 }, Life = 0.6, G = 30, Near = 9, Colors = { s.color, WHITE, GOLD } })
		end })
		sound(t + 0.02, if p.kind == "paw" then "PillowPat" else "MoonBoing", { Pitch = 0.85 + 0.06 * n, Volume = 0.8 })
		sound(t + 0.1, if last then "WhooshBig" elseif n == 1 then "WhooshFast" else "WhooshBy", { Pitch = 0.9 + 0.05 * n, Volume = 0.8 })
		if p.kind == "paw" and p.rise > 10 then -- down on its front paws again
			cue(t + 0.74, { Sfx = "HitSub", Opts = { Volume = 0.35 }, Shake = { 0.5, 0.25 }, Do = function()
				dust(s.cf.Position - V(s.side * 0.2 * s.deep, 0, 0), 9, 20, 34, 13)
			end })
		end
	end
	sound(mid, "PillowPat", { Pitch = 1.2 })
	sound(mid + 0.05, "SlideWhistleDown", { Pitch = 1.5, Volume = 0.5, Land = 0.35 })
	sound(mid + 0.45 * hold, "DizzyStars", { Volume = 0.8 })
	sound(list[j + 1].t + 0.25, "SighOut", { Volume = 0.8 })
	sound(P.catch - 0.75, "SlideWhistleDown", { Land = 0.7, Pitch = 0.8 })
	cue(P.catch, { Sfx = "PillowPat", Opts = { Pitch = 0.8 }, Shake = { 0.6, 0.25 }, Do = function()
		dust(w.Space * palm(P.catch), 9, 3, 18, 6)
		local dusk = kit.light(0.3)
		dusk.ClockTime = nil
		Sets.Look({ Light = dusk }, 0.5)
	end })
	sound(P.catch + 0.02, "BodyThud", { Volume = 0.5 })
	sound(P.catch + 0.05, "Hush", { For = P.rise - P.catch, To = 0.06 })
	lights(w, P, cue)
	for _, q in throws do
		local t = q[1]
		if t < P.Length - 0.2 then
			cue(t, { Sfx = "WhooshFast", Opts = { Pitch = 0.9 }, Do = function()
				dust(w.Space * palm(t), 7, 4, 16, 4)
			end })
			sound(t, "MetalNod", { Volume = 0.7, Pitch = 1.1 })
			sound(t + 0.2, "LeafGiggle", { Pitch = 0.7 })
			sound(t + q[2], "PillowPat")
		end
	end
	sound(P.hero + 0.7, "CrowdPets", { Volume = 0.7 })

	-------- what he does
	w.acts = { { 0, "cheer", NYAH, 0.01 }, { 0.98, "cheer", RUMP, 0.25 }, { P.peep + 0.4, "gasp", FROZEN, 0.12 }, { P.hit, "gasp", STAR, 0.08 } }
	local function act(t, mood, own, blend)
		table.insert(w.acts, { t, mood, own, blend })
	end
	w.style = {}
	for n = 1, M do -- another figure on every flight
		local kind = if n == 1 then "wheel" elseif n == 2 then "runs" elseif n == j - 1 then "twirls" elseif n < j then "flips" elseif n == j then "limp" elseif n == j + 1 then "bored" elseif n < M then "rolls" else "lob"
		w.style[n] = kind
		local t = flights[n][1]
		if kind == "runs" then
			act(t, "gasp", RUNS, 0.12)
		elseif kind == "flips" then
			act(t, "cheer", PLANK, 0.12)
		elseif kind == "twirls" then
			act(t, "cheer", TWIRL, 0.12)
			act(mid + 0.1, "cheer", WHIRL, 0.2)
			act(mid + 0.62 * hold, "gasp", LIMP, 0.2)
		elseif kind == "bored" then
			act(t, "cheer", BORED, 0.14)
		elseif kind == "rolls" then
			act(t, "gasp", TUCK, 0.12)
		elseif kind == "lob" then
			act(t, "cheer", TUCK, 0.1)
			act(t + 0.5, "cheer", TADA, 0.18)
			act(t + 1.2, "gasp", FLAPS, 0.12)
		end
	end
	act(P.catch, "gasp", PLOP, 0.08)
	act(P.catch + 0.5, "gasp", WHERE, 0.2)
	act(P.rise + 0.18, "gasp", HOTFEET, 0.16)
	act(P.rise + 0.55, "gasp", SMALL, 0.25)
	act(throws[1][1], "cheer", JOY, 0.15)
	act(throws[1][1] + 0.85, "gasp", FLAPS, 0.12)
	act(throws[1][1] + throws[1][2], "cheer", WHERE, 0.1)
	act(throws[2][1], "cheer", TADA, 0.15)
	act(throws[2][1] + 1.05, "gasp", FLAPS, 0.12)
	local track = {}
	for _, a in w.acts do
		table.insert(track, { a[1], a[2], a[4] })
	end
	w.turns, w.out, w.eye = mid - 0.4, out, face * V(0.22 * h.size.X, 0.1 * h.size.Y, -h.size.Z / 2)
	return {
		Length = P.Length, Settle = P.hero + 0.65, Shots = shots, Cues = cues, Track = track,
		Slow = { { At = list[M].t + 0.82, Speed = 0.25, For = 0.8, In = 0.1, Out = 0.16 }, { At = P.open + 0.06, Speed = 0.25, For = 0.8, In = 0.06, Out = 0.12 } },
	}
end

local function relayStep(w, film, dt)
	local T, S, me, kit = film.T, w.Set, w.Me, w.kit
	local list, M = w.statues, #w.statues
	stage(w, false, T >= w.turns)
	near(w, 330)
	hall(w, T, dt, P)
	local p, i, u = w.where(T)
	local here = w.Space * p

	-- the first: its eyes open, then the stone falls off it from the face down
	local one = list[1]
	if T >= P.peep and not one.bare then
		one.bare = true
		for _, e in one.parts do
			if not e.bare then
				if e.eyes or e.lid or T >= P.peep + 0.45 + 0.6 * (1 - clamp(e.y, 0, 1)) then
					strip(e)
				else
					one.bare = false
				end
			end
		end
	end
	for n, s in list do
		if s.near or not s.r.base then
			local v, done = T - s.t, s.t + s.play.hold
			local lives = T > s.at and T < P.hush
			local key = if v > -1 and T < done + 1.1 or lives then T else if s.awake then 1 else 0
			if key ~= s.key then
				s.key = key
				local base = s.play.pose(v)
				s.r.base = base
				if lives and T > done + 0.3 or s.play.kind == "paw" and T > s.at + 0.25 and n > 1 then
					gaze(s, here, dt, s.r.turn, 1.1)
				end
				put(s.r, base, s.r.turn)
			end
		end
	end

	-- the last one looks at what it has in its hands
	local g = w.giant
	local pose = posed(w.copies, T)
	local d = g.base:PointToObjectSpace(if T < P.catch - 0.5 then w.Space * w.flights[M][4] else here) - (g.joint.Neck or V(0, 0.8 * kit.TALL, 0))
	pose.Neck = V(0.85 * clamp(math.deg(math.atan2(d.Y - 8, math.sqrt(d.X * d.X + d.Z * d.Z))), -30, 34), 0.8 * clamp(math.deg(math.atan2(-d.X, -d.Z)), -50, 50))
	golemPose(g, pose, 0)

	-- him
	local x = w.extra
	table.clear(x)
	me.Flying, me.Grounded, me.Roll, me.Look = false, false, 0, nil
	local eye = w.lens()
	local to = eye - here
	local front = CFrame.lookAt(V(), V(to.X, 0.55 * clamp(to.Y, -14, 14), to.Z)) -- his face to the lens
	local drop = V(0, -(if me.rig then me.rig.drop else 2), 0)
	local function figure(kind, v) -- how he turns on a flight, v = 0 ... 1
		if kind == "wheel" then
			return ANG(0, 0, 2 * pi * v)
		elseif kind == "runs" then
			return ANG(rad(-12), 0, rad(7 * sin(T * 9)))
		elseif kind == "flips" then
			return ANG(-2 * pi * v, 0, 0)
		elseif kind == "twirls" then
			return ANG(0, 4 * pi * v, 0)
		elseif kind == "limp" then
			return ANG(rad(-30 * sin(pi * v)), 0, rad(24 - 100 * v))
		elseif kind == "bored" then
			return ANG(0, 0, rad(-80 + 8 * sin(T * 5)))
		elseif kind == "rolls" then
			return ANG(-4 * pi * v, 0, 0)
		elseif kind == "lob" then
			return ANG(-4 * pi * smooth(clamp(v / 0.34, 0, 1)) - rad(40) * smooth((v - 0.62) / 0.2), 0, rad(8 * sin(T * 5)))
		end
		return ONE
	end
	local turn
	if T < w.flights[1][1] then
		local look = CFrame.lookAt(V(), -w.out)
		local away = smooth(span(T, 0.98, 1.3))
		turn = look:Lerp(front, away) * ANG(0, 0, rad(9 * sin(T * 7) * (1 - away)))
		if away > 0 and away < 1 then
			turn = look * ANG(0, pi * away, 0)
		end
		local k = 1 - span(T, P.peep + 0.38, P.peep + 0.46)
		x.LElbow, x.RElbow = V(0.35 * sin(T * 26) * k * (1 - away)), V(0.35 * sin(T * 26 + 2) * k * (1 - away))
		x.Root = V(0, 0, 0.3 * sin(T * 17) * away * k)
		me.Look = if T > 2.38 then w.eye else nil
	elseif T < P.catch then
		local kind, was = w.style[i], w.style[i - 1]
		local s = list[i + 1]
		turn = front * figure(kind, u)
		if u >= 1 and s and s.play.hold > 0 then -- on its head: he spins like a top, and slower
			local v = span(T, w.flights[i][2], w.flights[i + 1][1])
			turn = front * ANG(rad(7 * v * sin(T * 12)), 6 * pi * (1 - v) ^ 2, rad(9 * v * sin(T * 12 + 1.5)))
		elseif u >= 1 and s then
			local v = span(T, w.flights[i][2], w.flights[i + 1][1])
			turn = turn:Lerp(front * figure(w.style[i + 1], 0), v)
		end
		if kind == "runs" and u < 1 then
			local v = T * 22
			x.LLeg, x.RLeg, x.LArm, x.RArm = V(0.95 * sin(v)), V(-0.95 * sin(v)), V(-0.8 * sin(v)), V(0.8 * sin(v))
			x.LKnee, x.RKnee = V(-0.5 * cos(v)), V(0.5 * cos(v))
		elseif kind == "bored" and u < 1 then
			x.LElbow = V(0.4 * sin(T * 13))
		end
		if i == M and T > w.flights[M][1] + 1.2 then
			x.LArm, x.RArm = V(0, 0, 0.8 * sin(T * 30)), V(0, 0, -0.8 * sin(T * 30))
			x.LLeg, x.RLeg = V(0.6 * sin(T * 21)), V(-0.6 * sin(T * 21))
		end
	else
		local fly = i > M and u < 1
		local back = smooth(span(T, P.rise + 0.5, P.rise + 0.78)) * (1 - smooth(span(T, w.flights[M + 1][1], w.flights[M + 1][1] + 0.3)))
		turn = CFrame.lookAt(V(), V(to.X, if fly then 0.7 * to.Y else 0, to.Z)) * ANG(0, pi * back, 0)
		local sits = if T < P.rise + 0.18 then 1 else if i > M and not fly then 1 else 0
		x.RootMove = drop * sits
		if T > P.rise + 0.18 and T < P.rise + 0.55 then -- the gold is warm under his feet
			local v = T * 24
			x.LLeg, x.RLeg = V(0.8 * math.max(0, sin(v))), V(0.8 * math.max(0, -sin(v)))
			x.LKnee, x.RKnee = V(-1 * math.max(0, sin(v))), V(-1 * math.max(0, -sin(v)))
		end
		if fly then
			local v = T - w.flights[i][1]
			if i == M + 2 then
				turn *= ANG(-2 * pi * smooth(span(v, 0.02, 0.5)), 0, 0)
			end
			if v > 0.95 then
				x.LArm, x.RArm = V(0, 0, 0.8 * sin(T * 30)), V(0, 0, -0.8 * sin(T * 30))
			end
		else
			me.Grounded = sits == 0 and T > P.rise + 0.6
		end
		if T > P.catch + 0.45 and T < P.rise + 0.15 then
			me.Look = here + turn * V(if sin(T * 5) > 0 then 14 else -14, 2, -8) -- where is he?
		elseif back > 0.4 then
			me.Look = (g.now or g.base) * V(0, 0.8 * kit.TALL, -16)
		end
	end
	me.Feet = CF(here) * turn * CF(0, -me.StandY, 0)
	w.kit.own(x, w.acts, T)
	me.Extra = x
	me:Mode(if T < P.hit then "hover" elseif T < P.catch then (if i == M and u > 0.3 then "flare" else "shake") elseif T < P.open then "ride" elseif i > M and u < 1 then "flare" else "ride")

	S.light.Color = Sets.Warm(WHITE:Lerp(w.accent, 0.3)):Lerp(GOLD, span(T, P.rise, P.open))
	S.light.Brightness, S.light.Parent.Position = 0.55 + 0.5 * w.flash, here + (if to.Magnitude > 0.1 then to.Unit * 8 else V()) + V(0, 6, 0)
	S.gilt.Color, S.gilt.Brightness = GOLD, 0.95 * span(T, P.open, P.snap)
	S.gilt.Parent.Position = w.Space * V(26, 128, kit.ROUND.Z + 44)
end

------------------------------------------------------------------------------------------------------------ the two ways

local WAYS = { [2] = { ride, rideStep }, [3] = { relay, relayStep } }

-- kit = what SetsHall lends: light own Words bayZ ROUND TALL
function Ways.Film(w, way, kit)
	w.kit, w.walk = kit, WAYS[way]
	w.day, w.sky, w.extra, w.flash = 0, -1, {}, 0
	golem(w)
	local o = w.walk[1](w, kit)
	o.Look = { Sky = w.Data.ZoneId or 1, Turn = 0, Haze = NIGHT:Lerp(WHITE, 0.45), Cloud = Color3.fromRGB(255, 226, 160), Light = kit.light(0) }
	o.Start = function()
		w.FX.Air({ tex = TX.feather or TX.twinkle, Box = V(110, 70, 110), rate = 14, life = NumberRange.new(3, 5), size = FXKit.seq({ 0.7, 1, 0.8 }, 0.3), alpha = FXKit.fade(0.1, 0.15, 0.6), speed = NumberRange.new(1, 5), accel = V(0, -1.4, 0), light = 0.5,
			spin = NumberRange.new(-60, 60), spread = Vector2.new(180, 180), color = ColorSequence.new(WHITE:Lerp(w.accent, 0.25)) })
	end
	return o
end

function Ways.Step(w, film, dt)
	w.walk[2](w, film, dt)
end

return Ways
