--!strict
-- RevealWays (2026-12-23, docs/FILM_VARIETY.md section 2; owner: "Make sure that if there are alot of cutscenes, they are all
-- unique, non repetitive so that its never boring"): the other ways into a pet's reveal. RevealRamp keeps the climb (one knock a
-- rarity, its seconds, its sound, the light in the cloud) and asks here what the player and the cloud do meanwhile:
--   2 the rodeo     RevealWayRodeo   he sits on the cloud and is thrown higher and higher: a comedy, from below and in front
--   3 the camp fire RevealWayFire    his chin on the cloud, at night by the wall; he knocks, something knocks back: a secret, close and low
--   4 the rope      RevealWayRope    a thread of lightning, a tug of war through the rain: a struggle, from the side, far, then at his heels
-- and three more held breaths before the world opens: 2 his hands, 3 the cloud alone in the dark and his breath, 4 an eye that looks
-- for him (in the films of GLOW 5 in its place, a window full of light). Any of them fits after any way: a way ends with the player back
-- at his place, the cloud at its own and the storm's light.
--   Ways.Turn(env) -> way, hush    Ways.Build(way, K) -> the length    Ways.Hush(env, hush, at, len, shots, cue, sfx)
-- A way is a function(K) -> { Open() -> 4.3, Fast(t), Shot(k, t), Dark(t, hardest), Shake(t, len), Short() -> function(at4), Hit(second, k,
-- quick), Move(T, dt), Back() }: its pictures at those seconds, what he does on a knock, both of them each frame, and all of it put back.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local RevealSet = require((script.Parent :: Instance):WaitForChild("RevealSet") :: ModuleScript) :: any
local Kit = require((script.Parent :: Instance):WaitForChild("RevealWayKit") :: ModuleScript) :: any

local M = {}

local V, RGB, turn = Vector3.new, Color3.fromRGB, CFrame.Angles
local smooth, seg = Kit.smooth, Kit.seg
local WHITE = Color3.new(1, 1, 1)
local PI = math.pi

-- which way and which hush: by turns, never the same twice running; a new player's very first reveal is the plain one
local count, first = math.random(0, 15), true
function M.At(n: number): (number, number)
	return n % 4 + 1, (n + n // 4) % 4 + 1
end
function M.Turn(env: any): (number, number)
	local way, hush = 1, 1
	if first and (tonumber(Players.LocalPlayer:GetAttribute("PetCount")) or 0) <= 3 then -- (no more than one flight brings home)
		count = 0
	else
		count += 1
		way, hush = M.At(count)
	end
	first = false
	return env.Take.Way or way, env.Take.Hush or hush
end

-- a way's pictures on the seconds of the climb
local WAYS = { [2] = "RevealWayRodeo", [3] = "RevealWayFire", [4] = "RevealWayRope" }
function M.Build(way: number, K: any): number
	local r, n = K.r, K.n
	local W = (require((script.Parent :: Instance):FindFirstChild(WAYS[way] or WAYS[2]) :: ModuleScript) :: any)(K)
	r.way = W
	if K.short then
		local at = K.rush(W.Short())
		K.last(at, 0.55)
		return at + 0.55
	end
	local t = W.Open()
	local from = 1
	if n > 6 then
		from = 5
		W.Fast(t)
		for k = 1, 4 do
			K.knock(t + 0.1 + 0.4 * k, k, 0.24, k > 1)
		end
		t += 2.15
	end
	for k = from, math.min(n, 6) do
		W.Shot(k, t)
		if k == 6 then
			K.afar(t)
		end
		K.knock(t + K.HIT[k], k, math.min(K.HIT[k] - 0.04, 0.5))
		t += K.LEN[k]
	end
	if n > 6 then
		local hardest = K.dark(t)
		W.Dark(t, hardest)
		t = hardest + 0.95
	end
	local hushAt = K.apart(t)
	W.Shake(t, hushAt - t)
	K.last(hushAt, 1.05)
	return hushAt + 1.05
end

------------------------------------------------------------------------------------------------------------ the held breaths

-- a part of one: no shadow, nothing to bump into, out of sight until its second
local function piece(env: any, shape: Enum.PartType, size: number, color: Color3, material: Enum.Material): BasePart
	local p = Instance.new("Part")
	p.Shape, p.Size, p.Color, p.Material = shape, Vector3.one * size, color, material
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.CFrame = env.AtCF(CFrame.new(0, -20, 0))
	p.Parent = env.Folder
	return p
end
-- a puff of cloud, by itself
local function puff(env: any, name: string, color: Color3): BasePart?
	local m = env.Prop(name, CFrame.new(0, -20, 0), 0.05)
	local p = m and m:FindFirstChildWhichIsA("BasePart", true)
	if m and p then
		p.Color, p.Parent = color, env.Folder
		m:Destroy()
	end
	return p
end
local function light(env: any, holder: BasePart, brightness: number, range: number): PointLight
	local l = Instance.new("PointLight")
	l.Color, l.Brightness, l.Range, l.Shadows = RGB(214, 226, 255), brightness, range, false
	l.Parent = holder
	return l
end

-- 2: his hands before the cloud, whose window has turned to him. They reach for its light, start back, and reach again. (2026-12-29: from nearer it was a
-- body without a head and the cloud's bare back; now his face is over them, lit by the window)
local AT_EASE = V(2, 0, 4)
local BACK = Kit.even(V(14, 20, 6), 74, AT_EASE, 0, V(2), V(10))
local REACH = Kit.even(V(48, 0, 4), 12, AT_EASE, 0, V(-14), V(24))
local function hands(env: any, at: number, len: number, shots: { any }, cue: any)
	local r = env.Ramp
	local place = env.Marks.Avatar.Unit * 5.3 -- (nobody sees him step up to it; the world finds him where he was)
	local me = CFrame.lookAt(place, Vector3.zero)
	table.insert(shots, { At = at, Mm = { 36, 41 }, Hand = 0.1, Soft = 0.2, Cam = { me * V(7.6, 4.6, -5.6), me * V(6.9, 4.5, -5.3) }, Look = function(): Vector3
		local head = me:PointToObjectSpace(env.Space:PointToObjectSpace(env.Avatar.Head()))
		return env.At(me * V(0.1, head.Y - 0.95, -2.1))
	end })
	cue(at - 0.04, { Do = function()
		env.Act(BACK, 0)
	end })
	cue(at + 0.08 * len, { Do = function()
		env.Act(REACH, 0.36 * len)
	end })
	cue(at + 0.52 * len, { Do = function()
		env.Act(BACK, 0.12 * len)
	end })
	cue(at + 0.74 * len, { Do = function() -- the light falls on them
		env.Act(REACH, 0.3 * len)
	end })
	r.hold = function()
		r.from, r.to = place, place
		r.dim, r.ember = if env.Short then 0.35 else 0.15, 0.35
	end
	r.still = function(u: number)
		env.Cloud.At(CFrame.lookAt(Vector3.zero, -place) + V(0, 1 + 0.08 * math.sin(u * 2.2), 0))
	end
	r.after = function()
		env.Cloud.At(nil)
		r.dim, r.ember = 0, nil
	end
end

-- 3: the cloud alone, small in the black, seen over his breath: he stands behind the lens
local BLACK = { ClockTime = 13, Brightness = 0, Ambient = RGB(4, 5, 10), OutdoorAmbient = RGB(5, 6, 12), ExposureCompensation = 0,
	AtmosphereDensity = 0.2, AtmosphereColor = RGB(6, 7, 14), AtmosphereDecay = RGB(4, 5, 10), Haze = 0 }
local DUSK = table.clone(BLACK) -- in a short film the engine's lamps do not burn yet
DUSK.Ambient, DUSK.OutdoorAmbient = RGB(38, 44, 74), RGB(62, 72, 116)
local function breath(env: any, at: number, len: number, shots: { any }, cue: any, sfx: any)
	local r = env.Ramp
	local lens = V(9, 3.6, 34)
	table.insert(shots, { At = at, Mm = 40, Hand = 0.12, Cam = { lens, lens + V(-0.4, 0, -1.6) }, Look = { V(7, 3.6, 0), V(6.4, 3.5, 0) } })
	local out: { any } = {}
	local parts: { BasePart } = {}
	cue(math.max(at - 0.6, 0.05), { Do = function()
		for i = 1, if env.Phone then 3 else 5 do
			local p = puff(env, if i % 2 == 0 then "Shared/PuffA" else "Shared/PuffB", RGB(226, 232, 250))
			if p then
				p.Transparency = 1
				p.Material = if env.Short then Enum.Material.Neon else p.Material
				table.insert(parts, p)
				table.insert(out, { p = p, size = p.Size, i = i })
			end
		end
		for i, l in { { V(-1.4, 5.6, 4.4), 5, 11 }, { lens + V(0.6, 0.8, -2), 5, 8 } } do -- one on the cloud, one on his breath
			local p = piece(env, Enum.PartType.Block, 0.2, WHITE, Enum.Material.SmoothPlastic)
			p.Transparency, p.CFrame = 1, env.AtCF(CFrame.new(l[1]))
			p.Name = "Still" .. i
			light(env, p, 0, l[3]):SetAttribute("Full", l[2])
			table.insert(parts, p)
		end
	end })
	sfx(at + 0.04, "BreathIn", 0.32, 0.8)
	r.hold = function()
		env.Light(if env.Short then DUSK else BLACK, 0)
		r.dim = if env.Short then 0.35 else -1.5
		r.ember = if env.Short then 0.7 else 0.45 -- its window goes on glowing
		r.from, r.to = lens + V(1, -3.6, 6), lens + V(1, -3.6, 6)
		for _, p in parts do
			local l = p:FindFirstChildWhichIsA("PointLight")
			if l then
				l.Brightness = l:GetAttribute("Full") :: number
			end
		end
	end
	r.still = function(u: number)
		for _, e in out do
			local w = seg(u, (0.16 + 0.07 * e.i) * len, (0.8 + 0.07 * e.i) * len) -- they leave one after the other and thin out
			local side = 0.24 * (e.i % 3 - 1)
			e.p.CFrame = env.AtCF(CFrame.new(lens + V(0.75 + side - 0.5 * w, -1.1 + 0.12 * (e.i % 2) + 0.8 * w, -3.6 - 2.2 * w)) * turn(e.i, e.i * 2 + w, 0.4 * w))
			e.p.Size = e.size * (0.3 + 0.75 * smooth(w)) * (0.8 + 0.1 * e.i)
			e.p.Transparency = if w <= 0 then 1 elseif env.Short then 0.8 + 0.2 * w else 0.35 + 0.65 * w
		end
	end
	r.after = function()
		env.Light(RevealSet.STORM_LIGHT, 0)
		r.dim, r.ember = 0, nil
		for _, p in parts do
			p:Destroy()
		end
	end
end

local face = turn(0, -0.2915, 0) -- where its window looks
-- close before the window
local function window(env: any, at: number, shots: { any })
	local function from(x: number, y: number, z: number): () -> Vector3 -- it hangs higher the harder it was knocked at
		return function()
			return env.At(env.Cloud.Core() + face * V(x, y, z))
		end
	end
	table.insert(shots, { At = at, Mm = 85, Hand = 0.1, Soft = 0.3, Cam = { from(0.9, 0.3, 7.9), from(0.6, 0.25, 7.1) }, Look = from(0, 0.02, 0.5) })
end

-- 4: an eye in the crack. It looks one way, the other, finds him, and shuts. (2026-12-29: a bare ball with a flat disc before it looked like a toy's. Now it is
-- modelled, tools/art/reveal_sets.py Eye: the iris lies sunk in the ball and turns with it, the lids are blocks that turn about the ball's own middle)
local TURNS = { "Ball", "Veins", "Iris", "Slit", "Clear" }
local function eye(env: any, at: number, len: number, shots: { any }, cue: any)
	local r = env.Ramp
	window(env, at, shots)
	local parts: { [string]: BasePart } = {}
	local home: { [string]: CFrame } = {}
	local slit = Vector3.one
	local h, sat = env.Color:ToHSV()
	local hue = if sat < 0.2 then RGB(255, 176, 46) else Color3.fromHSV(h, math.max(sat, 0.75), 1)
	cue(math.max(at - 0.6, 0.05), { Do = function()
		local dir = ReplicatedStorage:FindFirstChild("Assets")
		dir = dir and dir:FindFirstChild("RevealWorlds")
		dir = dir and dir:FindFirstChild("Eye")
		for _, src in if dir then dir:GetChildren() else {} do
			local p = (src :: any):Clone() :: MeshPart
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
			p.CFrame, p.Parent = env.AtCF(CFrame.new(0, -20, 0)), env.Folder
			home[src.Name], parts[src.Name] = CFrame.new(-(p:GetAttribute("Pivot") or Vector3.zero)), p
		end
		if not parts.Ball then
			return
		end
		parts.Iris.Color = hue:Lerp(Color3.new(), 0.4) -- (neon is brighter than its colour)
		parts.Shine.Color = RGB(150, 156, 176)
		parts.Clear.Transparency, parts.Clear.Reflectance = 0.86, 0.12 -- the wet skin over it
		slit = parts.Slit.Size
		parts.back = piece(env, Enum.PartType.Block, 1, RGB(16, 9, 38), Enum.Material.SmoothPlastic) -- nothing of the cloud's room shows beside it
		parts.back.Size = V(3.1, 2.5, 0.1)
		for name, l in { lamp = { WHITE, 7 }, warm = { hue, 3.2 } } do -- the storm's light on it, and what glows in the cloud from below
			parts[name] = piece(env, Enum.PartType.Block, 0.2, WHITE, Enum.Material.SmoothPlastic)
			parts[name].Transparency = 1
			light(env, parts[name], 0, l[2] :: number).Color = l[1] :: Color3
		end
	end })
	r.hold = function()
		for name, k in { lamp = 1.5, warm = 1.6 } do
			local l = parts[name] and parts[name]:FindFirstChildWhichIsA("PointLight")
			if l then
				l.Brightness = k
			end
		end
	end
	r.still = function(u: number)
		if not parts.back then
			return
		end
		local k = u / len
		local open = smooth(seg(k, 0.05, 0.17)) - smooth(seg(k, 0.66, 0.7)) + smooth(seg(k, 0.72, 0.77)) - smooth(seg(k, 0.88, 0.96))
		local side = 0.44 * smooth(seg(k, 0.2, 0.26)) - 0.94 * smooth(seg(k, 0.42, 0.48)) -- to its left, then to him
		local found = smooth(seg(k, 0.5, 0.56))
		local ball = CFrame.new(env.Cloud.Core()) * face * CFrame.new(0, 0.02 + 0.03 * found, -0.02) * turn(0, 0, 0.07)
		local look = ball * turn(-0.05 - 0.09 * found, side, 0)
		for _, name in TURNS do
			parts[name].CFrame = env.AtCF(look * home[name])
		end
		local wide = 1 + 1.1 * found + 0.06 * math.sin(u * 9) -- it opens wide at the sight of him
		parts.Slit.Size = slit * V(wide, 1, 1)
		parts.Shine.CFrame = env.AtCF(ball * turn(-0.03, 0.5 * side, 0) * home.Shine) -- the light stays where it falls, the eye turns under it
		parts.LidTop.CFrame = env.AtCF(ball * turn(0.12 - (0.58 + 0.14 * found) * open, 0, 0) * home.LidTop) -- (shut, their edges meet a little under the middle)
		parts.LidLow.CFrame = env.AtCF(ball * turn(0.12 + (0.34 + 0.08 * found) * open, 0, PI) * home.LidLow)
		parts.back.CFrame = env.AtCF(ball * CFrame.new(0, 0, -0.1))
		parts.lamp.CFrame = env.AtCF(ball * CFrame.new(-1, 1.6, 3))
		parts.warm.CFrame = env.AtCF(ball * CFrame.new(0.8, -1.05, 1.15))
	end
	cue(at - 0.05, { Do = function() -- shut, before the cut: for two pictures the window stood empty
		r.still(0)
	end })
	r.after = function()
		for _, p in parts do
			p:Destroy()
		end
	end
end

-- 5: light, where the others have the eye (owner, 2026-12-27, of Uncommon, Divine and Supreme: "Remove the eye"). The window is heaped
-- full of small clouds in the light of what is behind them (the second colour); they draw apart, and sparks of it float out
local GLOW: { [string]: { Color3 } } = {
	Uncommon = { RGB(176, 236, 120), RGB(255, 232, 140), RGB(140, 226, 176) },
	Sacred = { RGB(255, 226, 170), RGB(255, 240, 200), RGB(222, 224, 250) },
	Divine = { RGB(255, 196, 96), RGB(255, 226, 150), RGB(255, 158, 92) },
	Celestial = { RGB(140, 190, 255), RGB(206, 232, 255), RGB(140, 236, 216) },
	Supreme = { RGB(255, 150, 196), RGB(255, 222, 126), RGB(140, 236, 186), RGB(132, 196, 255), RGB(196, 156, 255) },
}
local HEAP: { Vector3 } = { V(-0.98, 0.52, 0), V(-0.3, 0.62, 0.12), V(0.42, 0.58, 0), V(1.02, 0.42, 0.1), V(-0.7, -0.04, 0.24), V(-0.27, 0.06, 0.32), V(0.31, 0, 0.3), V(0.78, -0.08, 0.26), V(-0.95, -0.56, 0.12), V(-0.24, -0.6, 0.26), V(0.46, -0.6, 0.16), V(1.04, -0.5, 0.06) }
local function light5(env: any, at: number, len: number, shots: { any }, cue: any, sfx: any)
	local r = env.Ramp
	window(env, at, shots)
	local colors = GLOW[env.Rarity]
	local heap: { any }, sparks: { BasePart } = {}, {}
	local back: BasePart?, lamp: BasePart? = nil, nil
	cue(math.max(at - 0.6, 0.05), { Do = function()
		local b, l = piece(env, Enum.PartType.Block, 1, colors[2], Enum.Material.Neon), piece(env, Enum.PartType.Block, 0.2, WHITE, Enum.Material.SmoothPlastic)
		b.Size, l.Transparency = V(3.3, 2.5, 0.1), 1 -- it closes the window behind them: no hole shows between two
		light(env, l, 0, 7)
		back, lamp = b, l
		for i, place in HEAP do -- in front in the colours, and a paler row in the gaps behind
			for row = 0, if env.Phone then 0 else 1 do
				local p = puff(env, if (i + row) % 2 == 0 then "Shared/PuffA" else "Shared/PuffB", colors[i % #colors + 1]:Lerp(WHITE, 0.25 + 0.4 * row))
				if p then
					p.Size = V(0.96, 0.78, 0.5) * (0.92 + 0.08 * (i % 3))
					table.insert(heap, { p = p, at = place + (if row == 0 then V(0, 0, 0.24) else V(0.3, 0.24, 0)), i = i, go = 1 - 0.8 * row })
				end
			end
		end
		for i = 1, if env.Phone then 6 else 12 do
			sparks[i] = piece(env, Enum.PartType.Block, 0.028 + 0.012 * (i % 3), colors[i % #colors + 1]:Lerp(Color3.new(), 0.3), Enum.Material.Neon) -- (neon is brighter than its colour)
		end
	end })
	sfx(at + 0.12 * len, "SparkleRise", 0.6, 1, { Over = true })
	r.hold = function()
		local l = lamp and lamp:FindFirstChildWhichIsA("PointLight")
		if l then
			l.Brightness = 1.7
		end
	end
	r.still = function(u: number)
		if not back or not lamp then
			return
		end
		local k = u / len
		local mid = CFrame.new(env.Cloud.Core()) * face
		local open = smooth(seg(k, 0.1, 1))
		back.CFrame = env.AtCF(mid * CFrame.new(0, 0, 0.06))
		back.Color = colors[2]:Lerp(Color3.new(), 0.6 - 0.3 * open)
		lamp.CFrame = env.AtCF(mid * CFrame.new(-0.6, 1.1, 3))
		for _, h in heap do
			local own = h.go * smooth(seg(k, 0.06 * (h.i % 4), 1))
			local bob = V(0, 0.03 * math.sin(u * 3 + h.i * 1.7), 0)
			local aside = if math.abs(h.at.X) < 0.5 and math.abs(h.at.Y) < 0.1 then 0.34 * own * math.sign(h.at.X) else 0 -- the two in the middle open like a curtain
			h.p.CFrame = env.AtCF(mid * CFrame.new(h.at * V(1 + 0.2 * own, 1 + 0.26 * own, 1) + bob + V(aside, 0, 0)) * turn(0, 0, 0.12 * math.sin(h.i * 2.1) * (1 + own)))
		end
		for i, p in sparks do
			local v = (0.37 * i + 0.8 * k) % 1
			p.CFrame = env.AtCF(mid * CFrame.new(0.95 * math.sin(i * 2.4) + 0.1 * math.sin(u * 4 + i), -0.85 + 1.75 * v, 0.72 + 0.9 * v * (i % 3) / 2) * turn(u * 2 + i, i, u * 3))
			p.Transparency = 1 - math.sin(PI * v) * smooth(seg(k, 0.05, 0.3))
		end
	end
	r.after = function()
		for _, h in heap do
			h.p:Destroy()
		end
		for _, p in sparks do
			p:Destroy()
		end
		if back and lamp then
			back:Destroy()
			lamp:Destroy()
		end
	end
end

local HUSH: { [number]: any } = { [2] = hands, [3] = breath, [4] = eye, [5] = light5 }
function M.Hush(env: any, hush: number, at: number, len: number, shots: { any }, cue: any, sfx: any)
	if hush == 4 and GLOW[env.Rarity] or hush == 3 and env.Rarity == "Uncommon" then -- (and the green film never goes black)
		hush = 5
	end
	(HUSH[hush] or hands)(env, at, len, shots, cue, sfx)
	cue(at - 0.04, { Do = function()
		env.Wings("fold", true)
	end })
	sfx(at, "Hush", nil, nil, { For = len, To = 0.03 })
	cue(at, { Do = function()
		env.Tremble(0.25)
		env.Plain.Rain(0.35)
	end })
	if hush ~= 5 then
		sfx(at + math.min(0.3, len * 0.4), "Heartbeat", 0.8, 0.7, { Over = true })
	end
end

return M
