--!nocheck
-- Cine/SetsTreeLooks (2026-12-24, docs/FILM_VARIETY.md section 6): the wings of the Sky Tree turn into their next look, at every
-- seventh of the levels bought there. Seven looks, seven films on the one set of Cine/SetsTree, none of them another one in other
-- colours: each changes them in a way of its own, with its own lens, its own part for him, its own first and last picture, and its own
-- opening (OPEN): how he hands the light over to the heart, and how it comes along the bough to the bought upgrade's medal. Common to
-- all are the heart's one beat, the medal's bell, and the length, 13.2 s.
--   2 the rainbow's pastels: colour is poured out of the heart into the wings; he runs along under it and is drenched
--   3 the northern night: all goes out; he lets the one light go that is left, and star by star the wings are drawn on the sky
--   4 the storm: seen only in the strokes, and in each of them another piece is the new one; he counts from the flash to the thunder
--   5 fire: they burn from the tips inwards to one ember; he blows on it, and out of it they rise again
--   6 ice: the frost runs after him and has him in the middle of a jump; one crack through everything, and it bursts
--   7 the galaxy: all of it is drawn into the heart, and that into his hands, to one black point; he touches it
--   8 Olympus: the light climbs them to a slow drum, a gate opens behind them, and he rises on a column of light into their halo
-- And two films of a group's first level (10.3 s, short 4.1), in which they only grow: the group Pens has its own in SetsTree.
--   Wings: the light lies before his feet like a board; it shoots up the trunk with him, and he breaks through its crown of cloud
--   Pets: his pets hand it on along the bough like a baton; the last one jumps into the heart with it, and comes flying out again
-- What lasts (the sky, which wings, how much of each feather) is read from the film's second in every frame, never set by a cue: a
-- skip passes the cues over. SetsTree hands its film over here (Looks.Film) and lends what they share (its Tree.Kit).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")

local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local Client = script.Parent.Parent
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))
local Wings = require(Client:WaitForChild("UI"):WaitForChild("SkyTreeWings"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local Looks = {}
local LOOK = {} -- look, or the group of a first level -> the function that fills in its film
local OPEN = {} -- look -> its second 1.7 to 4.2: adds to the same film, before the look does
local Kit = nil -- what SetsTree lends

local R, TX = FXKit.recipe, FXKit.T
local V, CF, rgb, ANG = Vector3.new, CFrame.new, Color3.fromRGB, CFrame.Angles
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, BLACK, GOLD = Color3.new(1, 1, 1), Color3.new(), rgb(255, 206, 92)
local PAINT = { rgb(255, 146, 184), rgb(255, 188, 128), rgb(255, 234, 128), rgb(150, 238, 184), rgb(140, 206, 255), rgb(200, 164, 255) } -- the rainbow's pastels
local AWAY = CF(9000, -4000, 12000)
local HELD = 0.045 -- the size of the medal he has in his hand (SetsTree)

-- his face, on a head that can move it (a painted one stays as it is): the moods, and the poses each of them goes with
local MOODS = {
	joy = { JawDrop = 0.45, LeftLipCornerPuller = 1, RightLipCornerPuller = 1, LeftCheekRaiser = 0.6, RightCheekRaiser = 0.6 },
	smile = { LeftLipCornerPuller = 0.9, RightLipCornerPuller = 0.9, LeftCheekRaiser = 0.4, RightCheekRaiser = 0.4 },
	awe = { JawDrop = 0.6, LeftEyeUpperLidRaiser = 1, RightEyeUpperLidRaiser = 1, LeftOuterBrowRaiser = 1, RightOuterBrowRaiser = 1, LeftInnerBrowRaiser = 1, RightInnerBrowRaiser = 1 },
	fright = { JawDrop = 0.85, LeftEyeUpperLidRaiser = 1, RightEyeUpperLidRaiser = 1, LeftInnerBrowRaiser = 1, RightInnerBrowRaiser = 1, LeftLipStretcher = 0.7, RightLipStretcher = 0.7 },
	strain = { LeftEyeClosed = 0.4, RightEyeClosed = 0.4, LeftBrowLowerer = 1, RightBrowLowerer = 1, LeftLipStretcher = 0.8, RightLipStretcher = 0.8 },
	shut = { LeftEyeClosed = 1, RightEyeClosed = 1, LeftBrowLowerer = 0.6, RightBrowLowerer = 0.6, LeftLipStretcher = 0.8, RightLipStretcher = 0.8 },
	laugh = { JawDrop = 0.7, LeftEyeClosed = 1, RightEyeClosed = 1, LeftLipCornerPuller = 1, RightLipCornerPuller = 1, LeftCheekRaiser = 1, RightCheekRaiser = 1 },
	oops = { LeftInnerBrowRaiser = 1, RightInnerBrowRaiser = 1, LeftEyeUpperLidRaiser = 0.7, RightEyeUpperLidRaiser = 0.7, LeftLipStretcher = 0.9, RightLipStretcher = 0.9 },
	think = { LeftOuterBrowRaiser = 1, RightBrowLowerer = 0.9, LipPresser = 0.6, MouthLeft = 0.5 },
	blow = { Pucker = 1, LeftCheekPuff = 0.8, RightCheekPuff = 0.8, LeftOuterBrowRaiser = 0.5, RightOuterBrowRaiser = 0.5 },
	bliss = { LeftEyeClosed = 1, RightEyeClosed = 1, LeftLipCornerPuller = 1, RightLipCornerPuller = 1, LeftCheekRaiser = 0.5, RightCheekRaiser = 0.5 },
	smug = { LeftEyeClosed = 0.45, RightEyeClosed = 0.45, LeftLipCornerPuller = 1, RightLipCornerPuller = 0.4, LeftOuterBrowRaiser = 0.8 },
}
local FACE, MUSCLES = {}, {}
for mood, poses in {
	bliss = "treeHug treeHugKick treeOffer",
	joy = "treeFling treeSafe treeFreeA treeFreeB treeSkateL treeSkateR treeProud treeWhee treeCarveL treeCarveR treeFlopUp",
	smile = "treeDandyBye treeRunA treeRunB treeCup treeBearA treeBearB treeSurf treeRing",
	awe = "treeLoft treeGrasp treeTurnA treeTurnB treeOffered treeLift treeGive treeGaze treeCatch treeLetGo treeBehold treeBall treeMarvel treeCrouchUp treeStoop treeHoldIn treeCatchA treeCatchB",
	fright = "treeTorn treeJolt treeFleeA treeFleeB treeCaught treeCling treeHurled treeDrop treeHopOn treeTrip treeHit",
	strain = "treeCoil treeSnatch treeSlam treeWind treePitch treeBoot treeReach treePress treeWindA treeWindB treeLand treeMarks treeSet treeUpper treeSprintA treeSprintB treePass treeOutA treeOutB",
	shut = "treeSplat treeFlop treeEars treeEarsLow treeHotA treeHotB treeShiver treeBump treePhew",
	laugh = "treeLapL treeLapR",
	oops = "treeFours treeSteerL treeSteerR treeJugL treeJugR treeKnot treeSoaked treeSoakedL treeSoakedR treeEarsOff treeBrake treeDizzyA treeDizzyB treeWho treeTeeterA treeTeeterB treeNaught treeBye",
	think = "treeCountA treeCountB treeHuh treeOver treePoke treeToe",
	blow = "treeDandyIn treeDandyOut treeFingers treeFlap treeInhale treeBlow treePuff",
	smug = "treeFinger treeCool treeFold",
} do
	for name in poses:gmatch("%w+") do
		FACE[name] = mood
	end
	for k in MOODS[mood] do
		MUSCLES[k] = 0
	end
end
local function face(f) -- after his body's step
	local me, now = f.me, f.face
	local key = me.mask and me.Track[me.key]
	if key then
		local mood, blink = MOODS[FACE[key[2]]] or {}, me.T % 3.3 < 0.12
		for k, v in now do
			local want = if blink and (k == "LeftEyeClosed" or k == "RightEyeClosed") then 1 else mood[k] or 0
			now[k] = v + (want - v) * (1 - math.exp(-16 * f.dt))
			me.mask[k] = now[k]
		end
	end
end

------------------------------------------------------------------------------------------------------------ what they are made of

-- the light of a world, only a share o of it, its air and its shadows drawn to a colour
local function dimmed(n, o, shade)
	local L = table.clone(Kit.WORLDS[n].Light)
	L.Brightness, L.ExposureCompensation = L.Brightness * o, L.ExposureCompensation - 0.9 * (1 - o)
	if shade then
		for _, k in { "Ambient", "OutdoorAmbient", "AtmosphereColor", "AtmosphereDecay" } do
			L[k] = shade:Lerp(L[k], o)
		end
	end
	return L
end

-- the pictures of a pair of wings in look n, from the shoulder outward: l its label, side, out (0 the shoulder, 1 the outermost
-- feather), bone (the arm and its down), low (of a second pair)
local function feathers(P, n)
	local L, list = Wings.LOOKS[n], {}
	for l in P.labels do
		local i = tonumber(l.Name:match("%d+$"))
		local key = l.Name:sub(5)
		local bone = not i or key:sub(1, 1) == "a" or key:sub(1, 1) == "d"
		local mine = if bone then not i or L.Second ~= nil else i <= L.N + (if L.Second then L.Second.N else 0) -- (what the film before left visible goes with the rig's next step)
		if l.Visible and mine then
			table.insert(list, { l = l, side = if l.ImageRectSize.X > 0 then 1 else -1, i = if bone then 0 else i, bone = bone, low = if bone then i ~= nil else i > L.N,
				out = if bone then 0 elseif i <= L.N then 1 - (i - 1) / (L.N - 1) else 1 - (i - L.N - 1) / (L.Second.N - 1) })
		end
	end
	table.sort(list, function(a, b)
		return a.out < b.out or a.out == b.out and a.side < b.side
	end)
	return list
end

-- a feather that is there only from its root as far as Set(u) says (0 none of it, 1 all). tints: its colour along the way, { studs of a
-- feather's length behind that edge, colour }, the farthest first
local EDGE = 0.04
local SEEN = { [1] = FXKit.seqT({ 0, 0, 0.5 - EDGE, 0, 0.5 + EDGE, 1, 1, 1 }), [-1] = FXKit.seqT({ 0, 1, 0.5 - EDGE, 1, 0.5 + EDGE, 0, 1, 0 }) }
local function hues(side, tints)
	local keys = {}
	for _, k in tints do
		table.insert(keys, ColorSequenceKeypoint.new(0.5 - 0.5 * k[1], k[2]))
	end
	table.insert(keys, ColorSequenceKeypoint.new(1, tints[#tints][2]))
	if side < 0 then
		local back = {}
		for i = #keys, 1, -1 do
			table.insert(back, ColorSequenceKeypoint.new(1 - keys[i].Time, keys[i].Value))
		end
		keys = back
	end
	return ColorSequence.new(keys)
end
local function wipe(f, e, tints)
	local g = Instance.new("UIGradient")
	g.Transparency = SEEN[e.side]
	if tints then
		g.Color = hues(e.side, tints)
	end
	g.Parent = e.l
	table.insert(f.made, g)
	e.g, e.u = g, nil
	function e.Set(u)
		u = math.clamp(u, 0, 1)
		if u ~= e.u then
			e.u = u
			local x = (u * (1 + 2 * EDGE) - EDGE - 0.5) * e.side
			g.Offset = Vector2.new(x, 0)
			e.l.ImageTransparency = if u <= 0 then 1 else 0
		end
	end
	return e
end

-- the arm and its down are square pictures: they are there from their foot as far up as Set(u) says. tints: colours from foot to top
local function climb(f, e, tints)
	local g = Instance.new("UIGradient")
	g.Rotation = -90
	if tints then
		local keys = {}
		for i, c in tints do
			keys[i] = ColorSequenceKeypoint.new((i - 1) / (#tints - 1), c)
		end
		g.Color = ColorSequence.new(keys)
	end
	g.Parent = e.l
	table.insert(f.made, g)
	e.g, e.u = g, nil
	function e.Set(u)
		u = math.floor(32 * math.clamp(u, 0, 1) + 0.5) / 32
		if u ~= e.u then
			e.u = u
			local a, b = math.max(u - 0.08, 0.001), math.min(u + 0.02, 0.999)
			g.Transparency = NumberSequence.new(if u >= 1 or u <= 0 then 1 - u else { NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(math.min(a, b - 0.001), 0), NumberSequenceKeypoint.new(b, 1), NumberSequenceKeypoint.new(1, 1) })
		end
	end
	return e
end

local function shade(e, c) -- a wiped feather in one colour
	if c ~= e.c then
		e.c = c
		e.g.Color = ColorSequence.new(c)
	end
end
-- the point on a feather a share u of the way from its root (0) to its tip (1), in the world
local function on(e, u)
	local l, p = e.l, e.l.Parent.Parent
	local r, x = math.rad(l.Rotation), (u - 0.5) * l.Size.X.Scale * p.Size.X * e.side
	return p.CFrame * V((l.Position.X.Scale - 0.5) * p.Size.X + x * math.cos(r), (0.5 - l.Position.Y.Scale) * p.Size.Y - x * math.sin(r), 0.8)
end

-- the medal he brings along, k times the size of those on the boughs: its middle at cf of the set, its picture on cf's +Z side. No cf: out of sight
local function hold(f, cf, k)
	local m = f.S.small
	if cf then
		if math.abs(m:GetScale() - k) > 1e-3 then
			m:ScaleTo(k)
		end
		m:PivotTo(f.w.Space * cf * CF(0, 20 * k, 0))
	end
	local to = if cf then f.w.Folder else nil
	if m.Parent ~= to then
		m.Parent = to
	end
end

-- how far the heart reaches to each side at height y, and the point of its front a share x (-1 to 1) of that way off its middle
local ACROSS = { 5.2, 0.2, 7.8, 0.9, 11.2, 3.3, 14.3, 6.3, 17.7, 10, 24, 17, 31, 22, 40, 23 }
local function skin(x, y)
	local across = ACROSS[#ACROSS]
	for i = 1, #ACROSS - 2, 2 do
		if y < ACROSS[i + 2] then
			across = ACROSS[i + 1] + (ACROSS[i + 3] - ACROSS[i + 1]) * span(y, ACROSS[i], ACROSS[i + 2])
			break
		end
	end
	return V(x * across, y, Kit.gold(y) * math.sqrt(1 - x * x))
end

local function show(P, on) -- a whole pair
	if P.off ~= not on then
		P.off = not on
		for _, g in P.guis do
			g.Enabled = on
		end
	end
end

------------------------------------------------------------------------------------------------------------ the frame of a film

-- f: what a look works with. Its function adds shots, cues, sounds and poses, says with f.sky which world and light there is from
-- which second on, and gives f.last (the second of its last picture), f.come(T) (him in the first one) and f.play(T, q, dt): once a
-- frame, q being what goes on the set then, filled with what would be usual
local BEDS = { [4] = "BedStorm", [5] = "BedForge", [6] = "BedIce", [7] = "BedVoid" } -- what the old look's world sounds like
local function begin(w)
	local S, me, FX, B = w.Set, w.Me, w.FX, w.bough
	local f = { w = w, S = S, me = me, FX = FX, B = B, light = B.Colors[1], full = B.Colors[2], old = w.look0, new = w.look1, W0 = Kit.WORLDS[w.look0], W1 = Kit.WORLDS[w.look1], aura = Wings.LOOKS[w.look1].Aura,
		first = w.look1 == w.look0, -- a group's first level: its film says when the light is where (f.K), moves it and places him
		shots = {}, cues = {}, track = {}, skies = {}, now = 0, made = {}, pools = {}, q = {}, tail = 2.1, face = table.clone(MUSCLES), dt = 0,
		K = { light = 1.7, press = 1.7, sink = 2.02, hush = 2.24, beat = 2.56, ride = 2.9, gong = 3.86, open = 4.36 } }
	local K = f.K
	w.K = K
	function f.shot(t, o)
		o.At = t
		table.insert(f.shots, o)
	end
	function f.cue(t, o)
		o.At = t
		table.insert(f.cues, o)
	end
	function f.sound(t, k, opts)
		f.cue(t, { Sfx = k, Opts = opts })
	end
	function f.act(t, fn) -- something thrown about; never anything that lasts
		f.cue(t, { Do = fn })
	end
	function f.pose(t, name, blend, cut) -- cut: with a new shot, so there from its first frame
		table.insert(f.track, { t, name, if cut then 0.01 else blend, Cut = cut })
	end
	function f.steps(t0, t1, gap, a, b) -- two poses in turn: a walk, a run
		for i = 0, math.ceil((t1 - t0) / gap) - 1 do
			f.pose(t0 + i * gap, if i % 2 == 0 then a else b, if i == 0 then 0.01 else gap)
		end
	end
	-- from second t the sky and the ground of look n (and once it is the new one: its isles), in `light` or its own, within secs
	function f.sky(t, n, light, secs)
		table.insert(f.skies, { t = t, n = n, light = light, secs = secs or 0.4 })
	end
	-- blocks (or balls, discs) of this film's own, out of sight until `cf` gives them a place
	function f.pool(n, o)
		local pool = { p = {}, cf = table.create(n, AWAY), n = n }
		for i = 1, n do
			local p = Instance.new("Part")
			p.Name, p.Shape, p.Material, p.Size = "TreeLook", o.Shape or Enum.PartType.Block, o.Material or Enum.Material.SmoothPlastic, o.Size or Vector3.one
			p.Color, p.Transparency = o.Color or WHITE, o.Alpha or 0
			p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
			p.CFrame = AWAY
			p.Parent = w.Folder
			pool.p[i] = p
			table.insert(f.made, p)
		end
		table.insert(f.pools, pool)
		return pool
	end
	-- a limb of his in another colour: Set(share)
	function f.coat(name, color)
		local limb = me.Model:FindFirstChild(name)
		if not limb then
			return function() end
		end
		local h, was = Instance.new("Highlight"), nil
		h.Adornee, h.FillColor, h.FillTransparency, h.OutlineTransparency, h.DepthMode, h.Enabled = limb, color, 1, 1, Enum.HighlightDepthMode.Occluded, false
		h.Parent = w.Folder
		table.insert(f.made, h)
		return function(k)
			if k ~= was then
				was = k
				h.Enabled, h.FillTransparency = k > 0, 1 - k
			end
		end
	end
	-- another pair, already in the new look, a hand's breadth before the first: the old one turns into it piece by piece
	function f.second()
		local N = S.next
		if not N then
			N = Kit.wings(w, S)
			S.next = N
			N.frames["Rays-1"].Enabled = false
			table.remove(N.guis, table.find(N.guis, N.frames["Rays-1"]))
			N.Rig.Set(w.to)
			for _ = 1, 4 do -- new feathers swell for a third of a second; these have done so
				N.Rig.Step(0.1)
			end
		end
		N.Rig.Set(w.to)
		N.Hang()
		return N
	end

	f.sound(0, BEDS[f.old] or "BedSky")
	if f.first then
		return f
	end
	------------------------------------------------ what the openings work with: f.give(T, q) has the last word from K.press to f.part
	f.part, f.M = 4.15, B.End + V(0, -20, 0) -- the second the lens leaves the light at its medal; the middle of that medal, its face at + 5.4
	function f.prop(n, o) -- a pool that is gone when the opening is
		local p = f.pool(n, o)
		p.brief = true
		return p
	end
	function f.burn(q, p, way, power) -- the light at p of the set. No way: it does not burn, only shines
		q.lamp, q.power, q.range, q.color = w.Space * p, power or 1.2, 40, f.full:Lerp(WHITE, 0.2)
		w.flame.Set(q.lamp, way ~= nil, way)
	end
	function f.spit(p, way, colors) -- small sparks behind it instead, where the lens is near: the tail of its fire would hide him
		FX.Chunks({ At = w.Space * p, N = 2, R = 0.5, Dir = way and -way, Spread = 0.4, Speed = 9, Size = { 0.1, 0.34 }, Life = 0.35, G = 10, Colors = colors or { f.full, f.light, WHITE }, Glow = true, Cool = colors and colors[2] or f.full, Near = 1 })
	end
	function f.ride(T) -- how far along the bough it is
		return smooth(span(T, K.ride, K.gong)) * 0.35 + span(T, K.ride, K.gong) * 0.65
	end
	function f.swing(cf) -- the bought medal, turned about its hook
		B.medal:PivotTo(w.Space * CF(B.End) * cf)
	end
	function f.into(p, o) -- second K.sink: it goes into the gold at p
		o = o or {}
		f.cue(K.sink, { Sfx = o.Sfx or "HitMagic", Opts = o.Opts or { Volume = 0.5 }, Shake = o.Shake or { 0.35, 0.3 }, Do = function()
			FX.Burst("TreeSink", function()
				return FXKit.layers(Kit.glints(20), R.embers(34, 26))
			end, w.Space * p, f.light, 1)
		end })
	end
	return f
end

-- the faces of a sky: the stage keeps them to itself, so it puts that sky up for a moment, behind the closed cloud
local function loadSky(n, back)
	Sets.Look({ Sky = n })
	local sky, ids = Lighting:FindFirstChild("FilmSky"), {}
	for _, s in { "Bk", "Dn", "Ft", "Lf", "Rt", "Up" } do
		table.insert(ids, sky and sky["Skybox" .. s] or nil)
	end
	Sets.Look({ Sky = back })
	task.spawn(FXKit.load, ids)
end

local function sky(f, secs) -- the entry f.now of its list
	local m, w, S = f.skies[f.now], f.w, f.S
	local W = Kit.WORLDS[m.n]
	if m.n ~= w.world then
		w.world = m.n
		Sets.Look({ Sky = if f.ahead ~= m.n then W.Sky else nil, Turn = 0, Haze = W.Cloud })
		f.FX.Air(Kit.air(m.n))
		Sets.Paint(S.ground, W.Ground)
		S.Rise(f.old, 0)
		f.turned = m.t
	end
	Sets.Look({ Light = m.light or W.Light }, secs)
end

local function step(w, film, dt)
	local f, S, me, K, T = w.Look, w.Set, w.Me, w.K, film.T
	local q, P = f.q, S.wings
	local late = T >= f.last + 0.74 -- a skip lands behind everything
	f.dt = dt
	for i = f.now + 1, #f.skies do -- a sky's six pictures come up a quarter of a second after it is asked for: ask before the moment
		local n = f.skies[i].n
		if n ~= w.world and f.ahead ~= n and T >= f.skies[i].t - (f.lead or 0.3) then
			f.ahead = n
			Sets.Look({ Sky = Kit.WORLDS[n].Sky, Turn = 0 })
		end
	end
	while f.skies[f.now + 1] and T >= f.skies[f.now + 1].t do
		f.now += 1
		sky(f, if late or f.skies[f.now + 1] and T >= f.skies[f.now + 1].t then 0 else f.skies[f.now].secs)
	end
	if f.turned and f.risen ~= 1 then -- the new world's isles come up
		f.risen = if late then 1 else span(T, f.turned, f.turned + 1.6)
		S.Rise(f.new, smooth(f.risen))
	end
	local size, hush = Kit.heart(w, T, dt)
	Kit.medals(w, T)
	local lamp, power = nil, 0
	local opening = not f.first and T >= K.press and T < f.part
	if f.first then
		Kit.grow(w, T, late)
	elseif not opening then
		lamp, power = Kit.carry(w, T, hush)
	end

	---- what would be usual
	local idle = 3 * math.sin(T * 1.75) + 7 * w.pulse
	q.tone = if w.world == f.new then 1 else 0
	q.at, q.k, q.spin = Kit.HUB + V(0, 0, Kit.BACK), Kit.BIG, 0
	q.back = 42 - 30 * smooth(span(T, K.beat, K.ride)) + idle -- half shut, as a bird rests; the beat wakes them, and the lens sees their front as it rides by
	q.first, q.second = true, false
	q.heart, q.size = V(0, 22 * (size - 1), 0), size
	q.lamp, q.power, q.range, q.color = lamp or me.Root.Position + V(2, 5, 7), if lamp then power else 0.9, if T < K.sink then 12 else 46, if lamp then f.full:Lerp(WHITE, 0.2) else GOLD:Lerp(WHITE, 0.5)
	q.meadow, q.own, q.glow = 0, true, 1 -- glow: the heart's own light
	Kit.cuts(me, T, dt)
	me.Flying, me.Grounded, me.Roll, me.Extra = false, true, 0, nil
	if f.first then
		me.Look = nil
	elseif T < K.press then
		f.come(T, q)
	end
	f.play(T, q, dt)
	if opening then
		q.own, w.fire, f.opened = true, true, true
		f.give(T, q)
	elseif T >= K.press and f.opened ~= false and not f.first then -- the lens has left it, or a skip: nothing of it stays
		f.opened = false
		S.small.Parent = nil
		me:Mode("idle")
		if f.left then
			f.left()
		end
	end

	---- on the set
	Kit.clouds(w, f.old, f.new, q.tone)
	S.meadow.Transparency = q.meadow
	S.heart.Set(CF(Kit.HUB + q.heart), q.size)
	S.glow.Brightness *= q.glow
	S.lamp.Color, S.lamp.Brightness, S.lamp.Range, S.lamp.Parent.Position = Sets.Warm(q.color), q.power, q.range, q.lamp
	for i, X in { P, S.next } do
		local on = if i == 1 then q.first else q.second
		show(X, on)
		if on then
			X.Rig.Step(dt)
			X.Hang()
			X.Stand(q.at + V(0, 0, 0.6 * (i - 1)), q.k)
			if q.spin ~= 0 or X.spun then -- about the heart, not about the panels' middle
				X.spun, X.back = q.spin ~= 0, nil
				X.middle = w.Space * CF(X.at) * ANG(0, 0, q.spin) * CF(0, 6.5 * Kit.UNIT * q.k, 0)
			end
			X.Swing(if w.Calm then (if T < K.ride then 40 elseif f.first and T >= K.open then 2 else 10) else q.back)
		end
	end
	Kit.rays(w, T, dt, hush)
	for _, p in f.pools do
		local gone = p.brief and p.live and not opening
		if gone then
			for i = 1, p.n do
				p.cf[i] = AWAY
			end
		end
		if p.brief then
			p.live = opening
		end
		if p.live or gone then -- moved together, once a frame, as long as its film says so
			workspace:BulkMoveTo(p.p, p.cf, Enum.BulkMoveMode.FireCFrameChanged)
		end
	end
	me:ShowWings(q.own)
	if w.Calm then
		me.Extra = nil
	end
end

local function clean(w)
	local f, S = w.Look, w.Set
	for _, x in f.made do
		x:Destroy()
	end
	S.small:ScaleTo(HELD) -- it was the board he rode, or a baton
	if f.clean then
		f.clean()
	end
	S.wings.rays.Visible = true
	for _, P in { S.wings, S.next } do
		show(P, P == S.wings)
		P.at, P.spun = nil, nil
		for l in P.labels do
			if l.Name:find("^Wing") then
				l.ImageTransparency = 0
			end
		end
		for _, g in P.guis do
			g.Brightness = 1.15
		end
	end
	S.meadow.Transparency = 0
end

-- what the seven openings have in common: the heart beats once, the medal rings, and off it the light leaps into the wings
local function struck(f)
	local w, FX, K, B = f.w, f.FX, f.K, f.B
	f.cue(K.beat, { Sfx = "Heartbeat", Opts = { Volume = 1.2, Pitch = 0.55 }, Shake = { 0.7, 0.3 }, Do = function()
		w.pulse = 1.2
		FX.Burst("TreeKnock", function()
			return FXKit.layers(R.twinkles(16), R.embers(30, 60))
		end, w.P(0, 24, 14), GOLD:Lerp(f.full, 0.25), 1)
	end })
	f.cue(K.gong, { Sfx = "BellToll", Opts = { Volume = 0.8, Pitch = 1.15 }, Shake = { 0.8, 0.3 }, Do = function()
		w.Flash(f.full, 0.08)
		FX.Burst("TreeGong", function()
			return FXKit.layers(R.embers(50, 90), R.twinkles(24))
		end, w.Space * (B.End + V(0, -20, 8)), f.light, 1)
	end })
	f.sound(K.gong + 0.02, "CrystalRing", { Volume = 0.5 })
	f.sound(K.gong + 0.28, "WhooshBy", { Volume = 0.7, Land = 0.2 })
end

function Looks.Film(w, kit)
	Kit = kit
	local f = begin(w)
	f.sky(-1, f.old)
	if not f.first then
		OPEN[f.new](f)
		struck(f)
	end
	LOOK[if f.first then w.group else f.new](f)
	for _, list in { f.shots, f.skies } do
		table.sort(list, function(a, b)
			return (a.At or a.t) < (b.At or b.t)
		end)
	end
	table.sort(f.track, function(a, b)
		return a[1] < b[1]
	end)
	local W0 = f.W0
	f.Step, f.Clean = step, clean
	function f.Late(_, film)
		face(f)
		if f.late then
			f.late(w, film)
		end
	end
	f.Film = {
		Length = f.last + f.tail, Settle = f.last + (f.settle or 0.75), Shots = f.shots, Cues = f.cues, Track = f.track, Slow = f.slow,
		Look = { Sky = W0.Sky, Turn = 0, Haze = W0.Cloud, Cloud = GOLD:Lerp(WHITE, 0.55), Light = W0.Light },
		Start = function()
			f.now = 1
			f.FX.Air(Kit.air(f.old))
			if f.new ~= f.old then
				loadSky(f.W1.Sky, W0.Sky)
			end
			w.Me:Mode("idle")
		end,
	}
	return f
end

------------------------------------------------------------------------------------------------------------ 2: colour is poured

-- He throws both arms round the heart's foot, the light between them, and it soaks in; then it rains upward, seen from under the tree
OPEN[2] = function(f)
	local w, S, me, FX, K, B, M = f.w, f.S, f.me, f.FX, f.K, f.B, f.M
	local hug = 1.92
	K.sink, K.hush, K.beat, f.part = 2.04, 2.3, 2.6, 4.2
	f.pose(K.press, "treeFling", nil, true)
	f.pose(hug - 0.05, "treeHug", 0.1)
	f.pose(2.28, "treeHugKick", 0.2)
	f.pose(f.part, "treePress", nil, true)
	local creep, crept, rng = f.prop(16, { Shape = Enum.PartType.Ball }), {}, Random.new(7) -- up the gold round him
	for i = 1, creep.n do
		crept[i] = { x = rng:NextNumber(-0.2, 0.85), y = rng:NextNumber(6.6, 8.6), t = K.sink + 0.05 * i, s = rng:NextNumber(0.28, 0.62) }
		creep.p[i].Size, creep.p[i].Color = Vector3.one * crept[i].s, if i % 3 == 0 then f.light else PAINT[i % 6 + 1]
	end
	-- the rain: from below up to the bough, farther and farther along it, the last ones against the medal; every fourth passes close to the lens
	local LENS, HITS = V(M.X * 0.16, 3.4, if M.Y < 60 then 74 else 44), { 3.46, 3.64, K.gong }
	local TURN = math.atan2(LENS.X - M.X, LENS.Z - M.Z)
	local rain, drops = f.prop(48, { Shape = Enum.PartType.Ball }), {}
	for i = 1, rain.n do
		local t = K.ride + 0.1 + 0.8 * i / rain.n
		local size, to = rng:NextNumber(1.6, 3.4), B.At(math.min(f.ride(t) * 1.05, 1)) + V(rng:NextNumber(-7, 7), -6, rng:NextNumber(-2, 9))
		if i % 4 == 0 then
			size, to = rng:NextNumber(0.7, 1.3), LENS:Lerp(V(to.X, 2, to.Z), 0.16) + V(rng:NextNumber(-6, 6), 90, rng:NextNumber(-4, 4))
		elseif t > HITS[1] - 0.1 then
			to = M + V(rng:NextNumber(-13, 13), -12, rng:NextNumber(0, 9))
		end
		drops[i] = { t = t, to = to, sec = if i % 4 == 0 then 0.8 else 0.55 }
		rain.p[i].Size, rain.p[i].Color = Vector3.one * size, if i % 3 == 0 then f.light else PAINT[i % 6 + 1]
	end
	function f.give(T, q)
		if T < K.ride then
			local u, knock = smooth(span(T, K.press - 0.1, hug)), 0.45 * Kit.dying(T, K.beat, 6)
			local bump = 0.16 * Kit.dying(T, hug, 9) * math.sin((T - hug) * 40)
			me.Feet = w.Space * CF(-5.6 + 3.7 * u - knock + bump, 4 + 1.1 * math.sin(math.pi * u) + knock, 0.7 - 0.5 * u) * ANG(0, -math.pi / 2 - 0.42 * u, 0)
			me.Grounded = u >= 1
			me.Look = nil
			local k = 1 - smooth(span(T, K.sink - 0.06, K.sink + 0.24))
			local chest = w.Space:PointToObjectSpace(me.Torso.Position)
			hold(f, if k > 0 then CF(math.min(chest.X + 1.15, -0.95), chest.Y + 0.1, 1.7) * ANG(0, -0.4, 0) else nil, HELD * 0.85 * math.max(k, 0.05))
			f.burn(q, V(-2.4, 9.6, 6), nil, 0.5 + 1.1 * span(T, K.sink, K.sink + 0.25) * (1 - 0.5 * Kit.dying(T, K.beat, 3)))
			q.range = 16
			for i, c in crept do
				local s = T - c.t
				local y = c.y + 2.5 * s + 13 * s * s
				creep.cf[i] = if s > 0 then w.Space * CF(skin(c.x, y) + V(0, 0, 0.3 * c.s)) else AWAY
			end
			return
		end
		creep.cf = table.create(creep.n, AWAY)
		hold(f)
		local u = f.ride(T)
		Kit.thread(B, u * B.Long)
		local p, way = B.At(math.min(u * 1.05, 1))
		p = (p + V(0, -9, 7)):Lerp(M + V(0, -9, 10), smooth(span(u, 0.8, 1)))
		f.burn(q, p, if T < K.gong then way else nil, 1.3)
		for i, d in drops do
			local x = 1 - (d.t - T) / d.sec
			rain.cf[i] = if x > 0 and x < 1 then w.Space * CF(d.to.X, d.to.Y - (d.to.Y + 6) * (1 - x * x), d.to.Z) else AWAY
		end
		local a = 0
		for _, t in HITS do
			a += 0.33 * Kit.thrown(span(T, t, t + 0.22))
		end
		f.swing(ANG(0, TURN * math.min(a, 1), 0) * ANG(a * (if M.Y < 60 then 0.4 else 1), 0, 0)) -- up and round to the lens
	end
	f.shot(K.press, { Cam = { V(2.6, 8.6, 13.4), V(3.4, 8.8, 11) }, Look = { V(-2.4, 7.2, 1), V(-1.3, 7.7, 1) }, Mm = { 38, 40 }, Hand = 0.25, Ease = "InOut", Grade = { Tint = f.W0.Tint, Contrast = 0.1, Saturation = 0.14, In = 0.2 } })
	local far = 0.4 * (M - LENS).Magnitude
	f.shot(K.ride, { Cam = LENS, Look = if w.Calm then M else function()
		local T = w.Film.T
		return w.Space * B.At(math.min(0.12 + 0.88 * f.ride(T), 1)):Lerp(M, smooth(span(T, 3.2, 3.62)))
	end, Mm = if w.Calm then far else { 16, far }, Roll = { if M.X > 20 then 9 else -9, 0 }, Hand = 0.3, Ease = "InOut" })

	f.sound(K.press, "ClothRush", { Volume = 0.6 })
	f.cue(hug, { Sfx = "PillowPat", Shake = { 0.25, 0.2 } })
	f.into(V(-0.9, 7.6, 1.4), { Sfx = "SparkleRise", Opts = { Volume = 0.6 }, Shake = { 0, 0 } })
	f.sound(2.26, "SighOut", { Volume = 0.8, Pitch = 1.15 })
	f.sound(K.ride - 0.05, "SwellRush", { Volume = 0.7, Land = K.gong - K.ride })
	for i = 0, 5 do
		f.sound(3 + 0.13 * i, "HueSplat", { Volume = 0.5, Pitch = 0.9 + 0.1 * i })
	end
	for i, t in HITS do
		f.cue(t, { Sfx = "HueSplat", Opts = { Volume = 0.8, Pitch = 0.75 + 0.1 * i }, Do = function()
			FX.Chunks({ At = w.Space * (M + V(0, -10, 8)), N = 14, R = 9, Dir = V(0, 1, 0.2), Spread = 0.7, Speed = 34, Size = { 0.8, 2.6 }, Life = 0.8, G = 50, Colors = { f.light, PAINT[i], PAINT[i + 3] }, Near = 3 })
		end })
	end
end

LOOK[2] = function(f)
	local w, S, me, FX, K = f.w, f.S, f.me, f.FX, f.K
	local pour, run, splat, wide, last = 4.2, 5.8, 7.85, 8.75, 11.05
	f.last = last
	local old, new = feathers(S.wings, f.old), feathers(f.second(), f.new)
	for _, e in new do
		e.hue = PAINT[(e.i * 5) % 6 + 1]
		if e.bone then
			climb(f, e, if e.l.Name == "Wingdown" then PAINT else nil)
		else
			wipe(f, e, { { 1, e.hue:Lerp(WHITE, 0.35) }, { 0.3, e.hue }, { 0, e.hue:Lerp(BLACK, 0.12) } })
		end
	end
	local function front(T) -- how far the colour has run: 0 the shoulder, 1 the outermost feather's root
		return 0.52 * smooth(span(T, pour + 0.2, run)) + 0.28 * span(T, run, wide) + 0.75 * smooth(span(T, wide, wide + 1.5))
	end

	------------------------------------------------ him
	f.steps(0, K.press, 0.2, "treeRunA", "treeRunB")
	function f.come(T)
		me.Feet = w.Space * CF(0, 0, 33 + 13 * (K.press - T))
		me.Look = w.P(0, 30, 0)
	end
	f.steps(run - 0.2, splat - 0.05, 0.19, "treeFreeA", "treeFreeB")
	f.pose(splat, "treeSplat", 0.07)
	f.pose(splat + 0.4, "treeSoaked", 0.3)
	f.pose(last, "treeSoakedL", nil, true)
	f.pose(last + 0.7, "treeSoakedR", 0.35)
	f.pose(last + 1.3, "treeProud", 0.3)
	local function way(T) -- how far down the path he is
		return 34 + 50 * span(T, run - 0.25, splat) + 2.5 * smooth(span(T, splat, splat + 0.25))
	end
	local coats = {}
	for i, name in { "Head", "UpperTorso", "LeftUpperArm", "RightUpperArm", "LeftLowerArm", "RightLowerArm", "LeftUpperLeg", "RightUpperLeg", "LeftLowerLeg", "RightLowerLeg" } do
		coats[i] = f.coat(name, PAINT[({ 1, 5, 3, 4, 2, 6, 6, 1, 4, 3 })[i]])
	end

	------------------------------------------------ the drops: each falls beside his way as he comes by, and leaves a puddle
	local n = 24
	local drops, pools = f.pool(n, { Shape = Enum.PartType.Ball }), f.pool(n, { Shape = Enum.PartType.Cylinder })
	local rng, fall = Random.new(5), {}
	for i = 1, n do
		local t = run + 0.05 + (splat - run + 0.5) * (i - 1) / n
		local size = rng:NextNumber(1.1, 2.6)
		fall[i] = { t = t, x = (if i % 2 == 0 then 1 else -1) * rng:NextNumber(2.4, if i % 3 == 0 then 4 else 13), z = way(t) + rng:NextNumber(-14, 7), s = size } -- never between the lens and his face
		drops.p[i].Size, drops.p[i].Color = Vector3.one * size, PAINT[i % 6 + 1]
		pools.p[i].Size, pools.p[i].Color = V(0.24, size * 2.3, size * 2.3), PAINT[i % 6 + 1]
	end
	local big = f.pool(1, { Shape = Enum.PartType.Ball, Size = Vector3.one * 4.6, Color = PAINT[1] })
	local cap = f.pool(7, { Shape = Enum.PartType.Ball })
	local CAP = { { "Head", V(0, 0.6, 0), 1.5, 1 }, { "Head", V(0.5, 0.42, 0.25), 0.8, 5 }, { "Head", V(-0.55, 0.4, -0.1), 0.7, 3 }, { "UpperTorso", V(0.62, 0.5, 0), 0.85, 4 }, { "UpperTorso", V(-0.62, 0.5, 0), 0.8, 2 },
		{ "LeftLowerArm", V(0, -0.5, 0), 0.62, 6 }, { "RightLowerArm", V(0, -0.5, 0), 0.62, 1 } }
	for i, c in CAP do
		cap.p[i].Color, cap.p[i].Size = PAINT[c[4]], Vector3.one * c[3]
	end
	for i, d in fall do
		f.act(d.t, function()
			FX.Chunks({ At = w.P(d.x, 0.6, d.z), N = 4, R = 0.4, Dir = V(0, 0.9, 0), Spread = 0.8, Speed = 17, Size = { 0.2, 0.55 }, Life = 0.55, G = 60, Colors = { drops.p[i].Color }, Near = 3 })
		end)
		if i % 2 == 0 then
			f.sound(d.t, "HarpNote", { Volume = 0.6, Pitch = ({ 1, 1.122, 1.26, 1.498, 1.682, 2 })[(i / 2 * 5) % 6 + 1] })
		end
	end
	-- before they fall, the same drops run up the wings' arms out of the heart, one arm each
	local ARM = Wings.ARM
	local function flow(i, u) -- set space
		local side, k = if i % 2 == 0 then 1 else -1, Kit.UNIT * Kit.BIG
		local a, b = 1 - u, V(0, 20, 12)
		local p = ARM[1] * (a * a * a) + ARM[2] * (3 * a * a * u) + ARM[3] * (3 * a * u * u) + ARM[4] * (u * u * u)
		return Kit.HUB + b:Lerp(V(side * p.X * k, -p.Y * k, Kit.BACK + 14), smooth(math.min(u * 3, 1))) + V(side * 7 * math.sin(i * 2.4 + u * 9), 0, 4 * math.cos(i + u * 7))
	end

	------------------------------------------------ the frame
	function f.play(T, q)
		local p = front(T)
		q.second = T > pour and T >= K.gong
		q.first = p < 1.3
		if q.second then
			local dry = math.floor(16 * smooth(span(T, last + 0.3, last + 1.4)) + 0.5) / 16 -- on him it stays
			for _, e in new do
				local u = (p - 0.86 * e.out) / 0.34
				e.Set(if e.bone then p / 0.55 else u)
				if e.dry ~= dry then
					e.dry = dry
					local c = e.hue:Lerp(WHITE, dry)
					if not e.bone then
						e.g.Color = hues(e.side, { { 1, c:Lerp(WHITE, 0.35) }, { 0.3, c }, { 0, c:Lerp(BLACK, 0.12 * (1 - dry)) } })
					elseif e.l.Name == "Wingdown" then
						local keys = {}
						for i, h in PAINT do
							keys[i] = ColorSequenceKeypoint.new((i - 1) / 5, h:Lerp(WHITE, dry))
						end
						e.g.Color = ColorSequence.new(keys)
					end
				end
			end
			for _, e in old do
				e.l.ImageTransparency = math.clamp(if e.bone then (p - 0.4) / 0.2 else (p - 0.86 * e.out) / 0.2, 0, 1)
			end
		end
		q.back = if T < K.ride then q.back elseif T < wide then 12 + 2 * math.sin(T * 1.75) else 5 + 2 * math.sin(T * 1.75)
		-- the colour comes up the heart's veins first
		if T >= K.gong then
			for i = 1, 4 do
				Sets.Paint(S.vein[i], PAINT[(i + math.floor(T * 6)) % 6 + 1])
			end
		end
		if T >= K.gong and T < wide then
			me.Feet = w.Space * CF(0, 0, way(T)) * ANG(0, math.pi, 0)
			me.Look = if T < splat then w.P(3, 8, way(T) + 12) else w.P(1, 4, way(T) + 14)
			q.lamp, q.power = w.P(3, 6, way(T) + 7), 1
		elseif T >= wide then
			me.Feet = w.Space * CF(0, 0, 92) * ANG(0, math.pi - 0.3, 0)
			me.Look = if T < last + 1.35 then nil else w.P(-9, 9, 116)
			q.lamp, q.power = w.P(-3, 8, 101), 1
		end
		q.own = T < K.gong
		if T >= run then -- the lens has cut: nobody sees them get smaller, and they fit into its picture
			q.k = if T < wide then 1 elseif T < last then 1.3 else 0.9
		end
		-- the drops
		drops.live = T >= pour and T < wide + 0.1
		pools.live, big.live, cap.live = drops.live, drops.live, T >= splat - 0.1
		if T < run then
			for i = 1, n do
				local u = (T - pour - 0.1 - 0.03 * i) / 1.05
				drops.cf[i] = if drops.live and u > 0 and u < 1 then w.Space * CF(flow(i, u)) else AWAY
			end
		elseif drops.live then
			for i, d in fall do
				local u = 1 - (d.t - T) / 0.7
				drops.cf[i] = if u > 0 and u < 1 then w.Space * CF(d.x, 34 * (1 - u * u), d.z) else AWAY
				pools.cf[i] = if T >= d.t then w.Space * CF(d.x, 0.1, d.z) * ANG(0, 0, math.pi / 2) else AWAY
			end
			local u = 1 - (splat - T) / 0.6
			big.cf[1] = if u > 0 and u < 1 then w.Space * CF(0, 5.6 + 26 * (1 - u * u), way(splat)) else AWAY
		end
		local wet = if T < splat then 0 else 0.62
		for i, set in coats do
			set(if i % 3 == 0 and T < splat + 0.12 then 0 else wet)
		end
	end
	function f.late(_, film)
		if film.T >= splat then
			for i, c in CAP do
				local limb = me.Model:FindFirstChild(c[1])
				cap.cf[i] = if limb then limb.CFrame * CF(c[2] * limb.Size) else AWAY
			end
			workspace:BulkMoveTo(cap.p, cap.cf, Enum.BulkMoveMode.FireCFrameChanged)
		end
	end
	f.sky(wide, f.new, nil, 0.3)

	------------------------------------------------ the sounds, what flies about
	f.sound(0, "CueRainbow", { Land = wide })
	f.sound(0.1, "WhooshBy", { Volume = 0.6, Land = 0.5 })
	f.act(pour + 0.05, function() -- it runs over
		w.pulse = 1.4
		FX.Chunks({ At = w.P(0, 50, 10), N = 24, R = 9, Dir = V(0, 1, 0.3), Spread = 0.6, Speed = 52, Size = { 1, 3 }, Life = 1.3, G = 62, Colors = PAINT, Near = 6 })
	end)
	f.sound(pour, "RiserReverse", { Volume = 0.6, Land = 0.3 })
	f.cue(pour + 0.3, { Sfx = "HitMagic", Shake = { 0.8, 0.5 } })
	f.sound(pour + 0.35, "GlideShimmer", { Volume = 0.8 })
	f.sound(pour + 0.5, "SparkleRise", { Volume = 0.6 })
	f.sound(splat, "WaterSplash")
	f.cue(splat, { Sfx = "Whack", Opts = { Volume = 0.6, Pitch = 0.75 }, Shake = { 0.8, 0.3 }, Do = function()
		FX.Chunks({ At = me.Head.Position, N = 26, R = 1, Dir = V(0, 0.5, 0.3), Spread = 1.1, Speed = 30, Size = { 0.3, 1 }, Life = 0.9, G = 62, Colors = PAINT, Near = 3 })
		FX.Dust({ At = me.Head.Position, N = 10, R = 1, Out = 16, S0 = 1, S1 = 4, Life = 0.5, Color = PAINT[1], Alpha = 0.4 })
	end })
	f.cue(wide + 1.35, { Sfx = "ChoirHit", Opts = { Volume = 0.8 }, Shake = { 0.8, 0.5 }, Do = function() -- it has reached the tips
		w.Flash(PAINT[3]:Lerp(WHITE, 0.5), 0.14)
		S.wings.burst = { t = 0, secs = 1, color = PAINT[1] }
		for side = -1, 1, 2 do -- it sprays off their ends
			FX.Chunks({ At = w.P(side * 170, 190, -24), N = 22, R = 60, Dir = V(side, 0.7, 0.4), Spread = 0.6, Speed = 120, Size = { 2.5, 7 }, Life = 1.7, G = 60, Colors = PAINT, Near = 3 })
		end
	end })
	f.sound(wide, "WingUnfurl", { Volume = 0.8 })
	for i = 0, 5 do
		f.act(last + 0.1 + 0.27 * i, function()
			FX.Chunks({ At = (if i % 2 == 0 then me.Hand.Position else me.Head.Position + V(-1.4, -2.4, 0)), N = 2, R = 0.2, Dir = V(0, -0.4, 0), Spread = 0.4, Speed = 3, Size = { 0.16, 0.34 }, Life = 0.7, G = 50, Colors = { PAINT[i + 1] }, Near = 2 })
		end)
	end

	------------------------------------------------ the lens
	f.shot(0, { Cam = { V(15, 3.7, 62), V(10, 3.4, 49) }, Look = { V(-2, 6, 46), V(-1, 11, 14) }, Mm = { 24, 21 }, Hand = 0.3, Ease = "InOut", Grade = { Tint = f.W0.Tint, Contrast = 0.1, Saturation = 0.12, In = 0.2 } })
	f.shot(pour, { Cam = { V(8, 44, 62), V(-6, 60, 190) }, Look = { V(0, 40, 0), V(0, 92, -40) }, Mm = { 24, 20 }, Hand = 0.3, Ease = "InOut", Grade = { Tint = f.W0.Tint, Contrast = 0.14, Saturation = 0.12, In = 0.05 } })
	f.shot(run, { Cam = function()
		local T = if w.Calm then splat + 0.7 else w.Film.T -- Reduced Motion: the lens waits where he ends, and he runs up to it
		local near = smooth(span(T, splat - 0.1, splat + 0.6))
		return w.P(2.6 - 1.8 * near, 2.2 + 1.8 * near, way(T) + 12.5 - 4 * near)
	end, Look = function()
		local T = if w.Calm then splat + 0.7 else w.Film.T
		local near = smooth(span(T, splat - 0.1, splat + 0.6))
		return w.P(0.6 - 0.6 * near, 6.8 - 2.4 * near, way(T))
	end, Mm = { 18, 26 }, Hand = 0.35, Ease = "Linear" })
	f.shot(wide, { Cam = { V(-30, 24, 300), V(0, 40, 330) }, Look = { V(0, 110, -40), V(0, 128, -40) }, Mm = { 19, 17 }, Hand = 0.25, Ease = "Out", Grade = { Tint = f.W1.Tint, Contrast = 0.1, Saturation = 0.16, In = 0.2 } })
	f.shot(last, { Cam = { V(-3.4, 3.6, 100.4), V(-4.4, 2.5, 103) }, Look = { V(-0.6, 4.4, 92), V(-1.6, 7.9, 88) }, Mm = { 28, 17 }, Hand = 0.25, Ease = "InOut" })
end

------------------------------------------------------------------------------------------------------------ 3: the wings are drawn on the night

-- One hand on his hip, he blows it off the other like a dandelion; then it is the only light there is, watched from far off as a star is
OPEN[3] = function(f)
	local w, S, me, FX, K, B, M = f.w, f.S, f.me, f.FX, f.K, f.B, f.M
	local puff, AT = 2.04, V(0, 4, 15)
	K.sink, K.hush, K.beat = 2.46, 2.5, 2.76
	f.pose(K.press, "treeDandyIn", nil, true)
	f.pose(puff - 0.06, "treeDandyOut", 0.1)
	f.pose(2.42, "treeDandyBye", 0.26)
	f.pose(f.part, "treePress", nil, true)
	local n, rng, seeds = 18, Random.new(6), {}
	local grain = f.prop(n, { Shape = Enum.PartType.Ball, Material = Enum.Material.Neon, Size = Vector3.one * 0.3, Color = f.light })
	local stem = f.prop(n, { Size = V(0.06, 0.8, 0.06), Color = f.light:Lerp(WHITE, 0.5) })
	local star = f.prop(1, { Shape = Enum.PartType.Ball, Material = Enum.Material.Neon, Color = f.light:Lerp(WHITE, 0.4) }) -- its body, seen from far off
	local tuft = f.prop(3 * n, { Size = V(0.95, 0.05, 0.1), Color = WHITE })
	for i = 1, n do
		seeds[i] = { to = skin(rng:NextNumber(-0.8, 0.8), rng:NextNumber(9, 14)), t = puff + 0.012 * i, sec = rng:NextNumber(0.42, 0.72), lift = rng:NextNumber(-0.4, 1.8), a = rng:NextNumber(0, 6) }
	end
	local side = if B.End.X > 20 then 1 else -1
	local FAR = V(130 * side, 24, 300)
	local TURN = math.atan2(FAR.X - M.X, FAR.Z - M.Z) -- the medal's face to the lens
	local dusk = table.clone(f.W0.Light) -- only what changes at once: the haze would still be dark in the next picture
	dusk.Brightness, dusk.ExposureCompensation = dusk.Brightness * 0.34, dusk.ExposureCompensation - 0.8
	dusk.Ambient, dusk.OutdoorAmbient = dusk.Ambient:Lerp(rgb(20, 18, 70), 0.7), dusk.OutdoorAmbient:Lerp(rgb(20, 18, 70), 0.7)
	f.sky(K.ride, f.old, dusk, 0)
	f.sky(f.part - 0.01, f.old, nil, 0)
	local function paint(dark) -- the four other boughs' own lights, and the great wings
		for _, e in S.bough do
			if e ~= B then
				Sets.Paint(e.thread, e.Colors[2]:Lerp(BLACK, 0.25):Lerp(rgb(12, 10, 40), dark))
				Sets.Paint(e.face, e.Colors[2]:Lerp(e.Colors[3], 0.25):Lerp(rgb(12, 10, 40), 0.8 * dark))
			end
		end
		for _, g in S.wings.guis do
			g.Brightness = 1.15 - 0.78 * dark
		end
		S.wings.rays.Visible = dark == 0
	end
	function f.left()
		paint(0)
	end
	function f.give(T, q)
		if T < K.ride then
			me.Feet, me.Look = w.Space * CF(AT), nil
			if T > puff + 0.35 then
				me.Look = w.P(0, 14, 5)
			end
			local palm = w.Space:PointToObjectSpace(me.Hand.Position)
			local from, k = palm + V(0, 1.05, 0), 1 - smooth(span(T, puff, puff + 0.2))
			hold(f, if k > 0 then CF(from) * ANG(0, 0.9 + 0.2 * math.sin(T * 5), 0) else nil, HELD * 0.8 * math.max(k, 0.05))
			for i, s in seeds do
				local u = span(T, s.t, s.t + s.sec)
				if u > 0 and u < 1 then
					local e = 1 - (1 - u) ^ 1.6
					local cf = w.Space * CF(from:Lerp(s.to, e) + V(0.5 * math.sin(T * 9 + s.a), s.lift * math.sin(math.pi * u), 0)) * ANG(0.5 * math.sin(T * 7 + s.a), s.a, 0.5 * math.cos(T * 8 + s.a))
					grain.cf[i], stem.cf[i] = cf * CF(0, -0.45, 0), cf
					for j = 0, 2 do
						tuft.cf[3 * i - j] = cf * CF(0, 0.42, 0) * ANG(0, j * math.pi / 3, 0)
					end
				else
					grain.cf[i], stem.cf[i] = if u >= 1 and T < K.beat then w.Space * CF(s.to) else AWAY, AWAY
					for j = 0, 2 do
						tuft.cf[3 * i - j] = AWAY
					end
				end
			end
			f.burn(q, if T < puff then from + V(1.4, 0.3, -1) else V(5, 9, 9), nil, 0.5 + 0.9 * span(T, K.sink, K.beat))
			q.range = 14
			return
		end
		if not f.sown then
			f.sown = true
			for _, p in { grain, stem, tuft } do
				p.cf = table.create(p.n, AWAY)
			end
			paint(1)
		end
		me.Feet, me.Look = w.Space * CF(AT), w.Space * M
		local u = f.ride(T)
		Kit.thread(B, u * B.Long)
		local p, way = B.At(math.min(u * 1.05, 1))
		p = (p + V(0, 2, 9)):Lerp(M + V(4 * side, 9, 13), smooth(span(u, 0.8, 1)))
		f.burn(q, p, if T < K.gong then way else nil, 1.7)
		q.glow = 0.2
		local size = 3.4 * (1 + 0.12 * math.sin(T * 24)) * (1 - span(T, K.gong - 0.08, K.gong + 0.1))
		star.p[1].Size = Vector3.one * math.max(size, 0.05)
		star.cf[1] = if size > 0.1 then w.Space * CF(p) else AWAY
		f.swing(ANG(0, TURN + side * math.rad(96) * (1 - Kit.thrown(span(T, 3.5, 3.88))), 0)) -- it turns to the light as a sunflower does
	end
	f.shot(K.press, { Cam = { V(13.6, 7, 8.4), V(12.4, 7, 6.6) }, Look = { V(0, 8.4, 12), V(0, 9.2, 10.4) }, Mm = { 34, 31 }, Hand = 0.15, Ease = "InOut", Grade = { Tint = f.W0.Tint, Contrast = 0.1, Saturation = 0.06, In = 0.2 } })
	f.shot(K.ride, { Cam = FAR, Look = if w.Calm then M else function()
		local u = f.ride(w.Film.T)
		return w.Space * B.At(math.min(u + 0.04, 1)):Lerp(M, smooth(span(u, 0.6, 0.95)))
	end, Mm = if w.Calm then 150 else { 62, 176 }, Hand = 0.03, Ease = "In", Grade = { Tint = rgb(190, 190, 255), Contrast = 0.22, Saturation = 0.05, In = 0.05 } })

	f.sound(K.press - 0.02, "BreathIn", { Volume = 0.7 })
	f.sound(puff, "BreathPuff", { Pitch = 1.05 })
	for i = 0, 5 do
		f.act(puff + 0.44 + 0.055 * i, function()
			FX.Burst("TreeSeed", function()
				return FXKit.layers(R.twinkles(4))
			end, w.Space * (seeds[i * 3 + 1].to + V(0, 0, 0.6)), f.light, 1)
		end)
		f.sound(puff + 0.44 + 0.055 * i, "StarPing", { Volume = 0.5, Pitch = ({ 1, 1.122, 1.26, 1.498, 1.682, 2 })[i + 1] })
	end
	f.sound(K.ride, "GlideShimmer", { Volume = 0.7 })
	f.sound(K.ride + 0.05, "HarpNote", { Volume = 0.6, Pitch = 0.75 })
	f.sound(3.42, "WhooshLow", { Volume = 0.4, Land = 0.2 })
end

LOOK[3] = function(f)
	local w, S, me, FX, K = f.w, f.S, f.me, f.FX, f.K
	local NIGHT, STAR = rgb(46, 44, 118), rgb(255, 224, 150)
	local out, alone, rise, last = 4.15, 6.25, 8.15, 11.05
	f.last = last
	local old, new = feathers(S.wings, f.old), feathers(f.second(), f.new)
	for _, e in old do
		(if e.bone then climb else wipe)(f, e)
		e.Set(1)
	end
	for _, e in new do
		(if e.bone then climb else wipe)(f, e)
		e.lit = rise + 0.5 + 1.25 * e.out -- when its star comes out
	end

	------------------------------------------------ him
	f.steps(0, K.press, 0.42, "treeWalkA", "treeWalkB")
	function f.come(T)
		me.Feet = w.Space * CF(0, 0, 35 + 7 * (K.press - T))
		me.Look = w.P(0, 34, 0)
	end
	local AT = V(0, 0, 74)
	f.pose(alone, "treeCup", nil, true)
	f.pose(rise - 0.62, "treeLift", 0.22)
	f.pose(rise - 0.38, "treeGive", 0.26)
	f.pose(last, "treeGaze", nil, true)
	local star = f.pool(1, { Shape = Enum.PartType.Ball, Size = Vector3.one * 0.3, Material = Enum.Material.Neon, Color = STAR:Lerp(WHITE, 0.5) })
	local shine = FX.Fire(2, { Size = 0.55, Color = STAR, Wake = 0.5 })
	local stars = f.pool(#new, { Shape = Enum.PartType.Ball, Material = Enum.Material.Neon, Color = WHITE:Lerp(f.aura, 0.25) })

	------------------------------------------------ the frame
	f.sky(out, f.old, dimmed(f.old, 0.5, NIGHT), 0.9)
	f.sky(out + 0.95, f.old, dimmed(f.old, 0.2, NIGHT), 0.9)
	f.sky(rise, f.new, dimmed(f.new, 0.5, NIGHT), 0)
	f.sky(rise + 1.4, f.new, nil, 1.6)
	function f.play(T, q)
		q.own = T < K.gong
		q.back = if T < K.gong then q.back else 8 + 1.5 * math.sin(T * 1.3)
		q.k = if T < alone then q.k elseif T < last then 1 else 0.8
		q.first, q.second = T < rise, T >= rise
		-- one light after the other goes out, from the tips inward, the heart's last
		if T >= out - 0.1 and T < rise then
			for _, e in old do
				local t = out + 1.15 * (1 - e.out)
				shade(e, WHITE:Lerp(NIGHT, smooth(span(T, t, t + 0.3))))
				e.l.ImageTransparency = 0.85 * smooth(span(T, t + 0.2, t + 0.75))
			end
			S.wings.rays.Visible = T < out + 0.5
		end
		local i = 0
		for key, e in S.bough do
			i += 1
			local gone = if T < out or T >= rise + 1 then 0 else smooth(span(T, out + 0.2 * i, out + 0.2 * i + 0.3)) * (1 - span(T, rise + 0.6, rise + 1))
			if gone > 0 or e.dark then
				e.dark = gone > 0
				Sets.Paint(e.thread, (if e == f.B then f.light else e.Colors[2]:Lerp(BLACK, 0.25)):Lerp(NIGHT:Lerp(BLACK, 0.4), 0.9 * gone))
				Sets.Paint(e.face, e.Colors[2]:Lerp(e.Colors[3], 0.25):Lerp(NIGHT:Lerp(BLACK, 0.3), 0.9 * gone))
			end
		end
		local dark = if T < out then 0 else smooth(span(T, out + 1.3, out + 1.75)) * (1 - 0.7 * smooth(span(T, rise + 1.2, rise + 2.4)))
		if dark > 0 then
			for v = 1, 4 do
				Sets.Paint(S.vein[v], f.light:Lerp(rgb(20, 14, 40), 0.92 * dark))
			end
		end
		q.glow = 1 - dark
		-- the one that is left
		star.live = T >= alone - 0.1 and T < rise + 0.75
		if T >= K.gong and T < last then
			me.Feet = w.Space * CF(AT) * ANG(0, if T < rise then math.pi else 0, 0)
			me.Look = if T < rise then nil else w.P(0, 60 + 50 * span(T, rise, rise + 1.5), 0)
			q.lamp, q.power, q.range, q.color = star.cf[1].Position, 1.15 + 0.12 * math.sin(T * 7), 14, STAR
			if T > rise + 0.5 then -- the wings' own light on his shoulders
				q.lamp, q.power, q.color = me.Root.Position + V(-3, 5, -5), 1.2 * span(T, rise + 0.5, rise + 1.5), f.aura
			end
		elseif T >= last then
			me.Feet = w.Space * CF(-3.6, 0, 97) * ANG(0, 0.12, 0)
			me.Look = if T < last + 0.95 then w.P(12, 80, 0) else w.P(30, 26, 60)
			q.lamp, q.power, q.range, q.color = w.P(-1, 6, 91), 1.1, 20, f.aura
		end
		if T >= rise then -- star by star, then curtain by curtain
			q.tone = smooth(span(T, rise, rise + 1))
			if T > rise + 1.1 then
				S.curtain.Set(f.aura, 0.34 + 0.36 * smooth(span(T, rise + 1.1, rise + 2.6)))
			end
			for i, e in new do
				local seen = smooth(span(T, e.lit, e.lit + 0.2))
				e.Set(1.05 * smooth(span(T, e.lit + 0.5, e.lit + 1.35)))
				local size = 5.4 * seen * (1 + 0.8 * Kit.dying(T, e.lit, 5) + 0.12 * math.sin(T * 5 + i)) * (1 - smooth(span(T, e.lit + 0.9, e.lit + 1.6)))
				stars.p[i].Size = Vector3.one * math.max(size, 0.05)
				stars.cf[i] = if e.bone or size < 0.1 then AWAY else CF(on(e, 0.95))
			end
			stars.live = T < last + 0.6
		end
	end
	function f.late(_, film)
		local T = film.T
		if star.live then -- between his hands; then it goes up into the sky
			local l, r = me.Model:FindFirstChild("LeftHand"), me.Hand
			local palm = if l then (l.Position + r.Position) / 2 else r.Position
			local u = smooth(span(T, rise - 0.3, rise + 0.7))
			star.cf[1] = CF(palm + V(0, 0.35 + 0.05 * math.sin(T * 5), 0) + V(0, 66 * u * u, -30 * u * u))
			star.p[1].CFrame = star.cf[1]
			star.p[1].Size = Vector3.one * (0.3 + 2.6 * u)
			S.lamp.Parent.Position = star.cf[1].Position + (if T < rise then w.Space:VectorToWorldSpace(V(0, 0.2, 1.7)) else Vector3.zero)
			shine.Set(star.cf[1].Position, true, V(0, 1, 0))
			f.shone = true
		elseif f.shone then
			f.shone = false
			shine.Set(w.P(0, 0, 0), false)
		end
	end

	------------------------------------------------ the sounds, what flies about
	f.sound(0, "CueStars", { Land = rise + 1.75 })
	for i = 0, 7 do -- the notes go down as they go out
		f.sound(out + 0.18 * i, "HarpNote", { Volume = 0.8 - 0.06 * i, Pitch = ({ 2, 1.782, 1.498, 1.335, 1.122, 1, 0.891, 0.749 })[i + 1] })
	end
	f.sound(out + 1.45, "Hush", { For = 1.2, To = 0.25 })
	f.sound(out + 1.5, "Heartbeat", { Volume = 0.8, Pitch = 0.5 })
	f.sound(alone + 0.35, "BreathIn", { Volume = 0.6 })
	f.sound(rise - 0.3, "StarLine", { Volume = 0.7 })
	for i = 0, 10 do
		f.sound(rise + 0.5 + 0.125 * i, "StarPing", { Volume = 0.55, Pitch = ({ 1, 1.122, 1.26, 1.498, 1.682 })[i % 5 + 1] * (if i >= 5 then 1.5 else 1) })
	end
	for i = 0, 5 do
		f.act(rise + 0.5 + 0.25 * i, function()
			for _, e in new do
				if not e.bone and e.lit <= w.Film.T and e.lit > w.Film.T - 0.26 then
					FX.Burst("TreeStar", function()
						return FXKit.layers(R.twinkles(5))
					end, on(e, 0.95), STAR, 1)
				end
			end
		end)
	end
	f.sound(rise + 1.2, "ChoirSwell", { Volume = 0.7 })
	f.sound(rise + 1.5, "GlideShimmer", { Volume = 0.6 })
	f.sound(last + 0.9, "BreathIn", { Volume = 0.35, Pitch = 0.9 })

	------------------------------------------------ the lens
	f.shot(0, { Cam = { V(-44, 9, 262), V(-40, 9, 258) }, Look = { V(0, 45, 0), V(0, 46, 0) }, Mm = { 40, 40 }, Hand = 0.1, Ease = "Linear", Grade = { Tint = f.W0.Tint, Contrast = 0.1, Saturation = 0.1, In = 0.2 } })
	f.shot(out, { Cam = { V(34, 34, 250), V(26, 34, 232) }, Look = { V(0, 86, -20), V(0, 78, -20) }, Mm = { 20, 21 }, Hand = 0.15, Ease = "Linear", Grade = { Tint = f.W0.Tint, Contrast = 0.14, Saturation = 0.12, In = 0.05 } })
	f.shot(alone, { Cam = { AT + V(1.5, 4.5, 6.2), AT + V(0.9, 4.3, 5.2) }, Look = { AT + V(0, 4.2, 0), AT + V(0, 4.7, 0) }, Mm = { 34, 36 }, Hand = 0.25, Ease = "InOut", Grade = { Tint = rgb(236, 232, 255), Contrast = 0.12, Saturation = 0.1, In = 0.3 } })
	f.shot(rise, { Cam = { AT + V(5, 1.6, 14), AT + V(3, 2.2, 25) }, Look = { AT + V(-1, 16, -20), V(0, 88, -40) }, Mm = { 21, 16 }, Hand = 0.2, Ease = "InOut", Grade = { Tint = f.W1.Tint, Brightness = 0.02, Contrast = 0.04, Saturation = 0.16, In = 0.3 } })
	f.shot(last, { Cam = { V(2, 2.4, 104.6), V(3, 2, 109) }, Look = { V(-2.4, 5, 90), V(-1.6, 21, 60) }, Mm = { 24, 15 }, Hand = 0.15, Ease = "InOut" })
end

------------------------------------------------------------------------------------------------------------ 4: seen only in the strokes

-- a jagged bolt of n blocks from a to b (set space), the first of them number `first` of the pool
local function bolt(f, pool, first, n, a, b, wide, seed)
	local rng, p, long = Random.new(seed), a, (b - a).Magnitude
	for i = 1, n do
		local q = a:Lerp(b, i / n)
		if i < n then
			q += V(rng:NextNumber(-1, 1), rng:NextNumber(-0.3, 0.3), rng:NextNumber(-0.4, 0.4)) * long * 0.085
		end
		local k = wide * (1.15 - 0.5 * i / n)
		pool.p[first + i - 1].Size = V(k, k, (q - p).Magnitude + k * 0.7)
		pool.cf[first + i - 1] = f.w.Space * CFrame.lookAt((p + q) / 2, q)
		p = q
	end
end

-- The wind has it out of his hand; he throws himself after it and slams it in; and it leaps from leaf to leaf, a picture for each leap
OPEN[4] = function(f)
	local w, S, me, FX, K, B, M = f.w, f.S, f.me, f.FX, f.K, f.B, f.M
	local off, got, slam, down = 1.98, 2.3, 2.5, 2.84
	K.sink, K.hush, K.beat = slam, 2.52, 2.7
	f.pose(K.press, "treeTorn", nil, true)
	f.pose(1.84, "treeCoil", 0.1)
	f.pose(off, "treeSnatch", 0.1)
	f.pose(got + 0.04, "treeSlam", 0.12)
	f.pose(down - 0.04, "treeFours", 0.08)
	local whirl = Sets.Curve({ V(1.1, 8.8, 15.4), V(4.6, 9.8, 17.4), V(6.4, 12.4, 14), V(4, 15, 9.6), V(1.6, 15.9, 9.4) })
	local UP, IN = V(0.7, 9.7, 11.4), V(0.2, 9.3, 8.1) -- his feet when he has it, and as it goes in

	-- its leaps: from the trunk to a leaf on one side, to one on the other, at last to the medal
	local side = if B.End.X > 20 then -1 else 1
	local HOP, at = { K.ride, 3.17, 3.44, 3.71 }, { [0] = V(0, 42, 4) }
	for i, u in { 0.24, 0.5, 0.78 } do
		local p, t = B.At(u)
		at[i] = p + t:Cross(Vector3.zAxis).Unit * 11 * (if i % 2 == 0 then 1 else -1) + V(0, 0, 5)
	end
	at[4] = M + V(0, 13, 8)
	local arcs = f.prop(56, { Material = Enum.Material.Neon, Color = f.light:Lerp(WHITE, 0.45) })
	for i = 1, 4 do -- a thin white core, and round it a glow in the group's colour
		bolt(f, arcs, 7 * i - 6, 7, at[i - 1], at[i], 0.8, 40 + i)
		bolt(f, arcs, 7 * i + 22, 7, at[i - 1], at[i], 2.8, 40 + i)
	end
	for i = 29, 56 do
		arcs.p[i].Color, arcs.p[i].Transparency = f.full, 0.6
	end
	local lit = table.clone(arcs.cf)
	-- and three small ones round the medal's rim, each moment in another place
	local rim, crack, rng = f.prop(30, { Material = Enum.Material.Neon, Color = f.light:Lerp(WHITE, 0.45) }), {}, Random.new(4)
	for i = 16, 30 do
		rim.p[i].Color, rim.p[i].Transparency = f.full, 0.6
	end
	local function crackle(a)
		for j = 0, 2 do
			local p = nil
			for i = 0, 5 do
				local b, r = a + 2.1 * j + 0.2 * i, 12.7 + rng:NextNumber(-1.3, 1.3)
				local q = V(r * math.cos(b), r * math.sin(b) - 20, 6.8 + rng:NextNumber(0, 1.4))
				if p then
					local e, long = 5 * j + i, (q - p).Magnitude
					crack[e] = CFrame.lookAt((p + q) / 2, q)
					rim.p[e].Size, rim.p[e + 15].Size = V(0.4, 0.4, long + 0.3), V(1.2, 1.2, long + 0.8)
				end
				p = q
			end
		end
	end
	function f.give(T, q)
		me.Look = nil
		if T < K.ride then
			local feet = V(0, 4, 17)
			if T >= off and T < got then
				local u = span(T, off, got)
				feet = feet:Lerp(UP, u) + V(0, 1.4 * math.sin(math.pi * u), 0)
			elseif T >= got and T < slam + 0.05 then
				feet = UP:Lerp(IN, smooth(span(T, got, slam)))
			elseif T >= slam + 0.05 then
				local u = span(T, slam + 0.05, down)
				feet = V(IN.X, IN.Y - (IN.Y - 4) * u * u, IN.Z + 4 * u)
			end
			me.Feet, me.Grounded = w.Space * CF(feet), T < off or T >= down
			local p, spin = nil, 0
			if T < got then
				p, spin = whirl(smooth(span(T, K.press - 0.06, got))), 14 * T
				me.Look = if T < off then w.Space * p else nil
			else
				p = w.Space:PointToObjectSpace(me.Hand.Position) + V(0, 0.4, -0.3)
				p = V(p.X, p.Y, math.max(p.Z, Kit.gold(p.Y) + 0.2))
			end
			local k = 1 - smooth(span(T, slam, slam + 0.12))
			hold(f, if k > 0 then CF(p) * ANG(0.4 * math.sin(spin), spin, 0.3 * math.cos(spin)) else nil, HELD * 1.15 * math.max(k, 0.05))
			f.burn(q, if T < slam then p + V(-0.6, -0.8, 1.6) else V(-1, 13, 11), nil, 0.7 + 1.4 * Kit.dying(T, slam, 3))
			q.range = 20
			arcs.cf, rim.cf = table.create(56, AWAY), table.create(30, AWAY)
			return
		end
		hold(f)
		me.Feet = w.Space * CF(V(IN.X, 4, IN.Z + 4))
		local n = 1
		for i, t in HOP do
			n = if T >= t then i else n
		end
		local since = T - HOP[n]
		Kit.thread(B, B.Long * ({ 0.3, 0.55, 0.85, 1 })[n])
		f.burn(q, at[n]:Lerp(at[n - 1], 0.3 * Kit.dying(T, HOP[n], 9)) + V(0, 0, 4), nil, 0.9 + 1.1 * Kit.dying(T, HOP[n], 6))
		if n ~= f.leapt then -- the leaf it lands on throws its sparks
			f.leapt = n
			FX.Burst("TreeLeap", function()
				return FXKit.layers(R.embers(30, 70), R.twinkles(10))
			end, w.Space * at[n], f.light, 1)
		end
		for i = 1, 56 do
			arcs.cf[i] = if math.ceil(((i - 1) % 28 + 1) / 7) == n and (since < 0.07 or since > 0.11 and since < 0.24) then lit[i] else AWAY
		end
		if n == 4 then
			local beat = if w.Calm then 1 else math.floor(T * 14)
			if beat ~= f.crackled then
				f.crackled = beat
				crackle(2.4 * beat)
			end
			for i = 1, 30 do
				rim.cf[i] = B.medal:GetPivot() * crack[(i - 1) % 15 + 1]
			end
		end
	end
	local storm = { Tint = f.W0.Tint, Contrast = 0.16, Saturation = 0.04, In = 0.1 }
	f.shot(K.press, { Cam = if w.Calm then V(-13, 8.6, 12.4) else { V(-9.6, 8.4, 9.4), V(-9, 11, 8.2) }, Look = if w.Calm then V(0.6, 9.8, 12.6) else { V(1.4, 8.8, 15.4), V(0.4, 12.6, 10), V(0.3, 8.8, 11) }, Mm = { 20, 22 }, Roll = { 10, -6 }, Hand = 0.7, Ease = "InOut", Grade = storm })
	if w.Calm then
		f.shot(K.ride, { Cam = M + V(side * 9, -6, 36), Look = M + V(0, 1, 4), Mm = 24 })
	else
		for i = 1, 3 do
			local p, t = B.At(({ 0.15, 0.4, 0.68 })[i])
			local s = if i % 2 == 0 then -side else side
			f.shot(HOP[i], { Cam = { at[i] + V(s * 20, -9, 26) - t * 4, at[i] + V(s * 17, -8, 23) }, Look = { p:Lerp(at[i], 0.4), at[i] }, Mm = 21, Roll = 17 * s, Hand = 0.8, Ease = "Out" })
		end
		f.shot(HOP[4], { Cam = { M + V(side * 13, -9, 30), M + V(side * 11, -7, 34) }, Look = M + V(0, 1, 5), Mm = { 25, 24 }, Roll = { 24 * side, 14 * side }, Hand = 0.8, Ease = "Out" })
	end

	f.sound(K.press, "StormGust", { Volume = 0.7, Pitch = 1.3 })
	f.sound(off, "WhooshFast", { Volume = 0.8 })
	f.act(K.press + 0.02, function()
		FX.Chunks({ At = w.P(-1, 6, 24), N = 9, R = 4, Dir = V(0.7, 0.35, -0.8), Spread = 0.3, Speed = 36, Size = { 0.15, 0.45 }, Life = 0.8, G = 5, Colors = { rgb(104, 204, 84), rgb(156, 130, 230), rgb(226, 226, 255) }, Near = 3 })
	end)
	f.into(V(0.3, 13.4, 7.4), { Sfx = "Whack", Opts = { Volume = 0.9 }, Shake = { 0.9, 0.35 } })
	f.sound(slam, "HitMagic", { Volume = 0.5, Pitch = 1.15 })
	f.cue(down, { Sfx = "BodyThud", Opts = { Volume = 0.5 }, Do = function()
		FX.Dust({ At = me.Feet.Position + V(0, 0.4, 0), N = 8, R = 1, Out = 14, S0 = 0.8, S1 = 3, Life = 0.6, Color = f.W0.Cloud, Alpha = 0.45 })
	end })
	for i, t in HOP do
		f.cue(t, { Sfx = "ZapDash", Opts = { Volume = 0.55 + 0.1 * i, Pitch = 0.9 + 0.1 * i }, Shake = { 0.4 + 0.1 * i, 0.15 } })
	end
end

LOOK[4] = function(f)
	local w, S, me, FX, K = f.w, f.S, f.me, f.FX, f.K
	local DEEP, BOLT = rgb(34, 44, 92), rgb(206, 236, 255)
	local first, count, far, low, last = 4.15, 5.75, 7.7, 9.35, 11.1
	local HIT = { 4.55, 7.05, 8.3, 9.8 } -- a second and more apart, and each dies away softly
	f.last = last
	local size = Kit.UNIT * w.wide / Kit.UNIT / Wings.Reach(Wings.LOOKS[f.new])
	local function wrist(side, k) -- where a wing's arm ends, for bolts
		return Kit.HUB + V(side * 5.6 * size * k, 8.4 * size * k, Kit.BACK + 8)
	end
	local bolts = f.pool(26, { Material = Enum.Material.Neon, Color = BOLT })
	local STRUCK = {
		{ { V(-52, 330, -30), Kit.HUB + V(0, 17, 4), 12, 4.6 }, { V(-30, 205, -20), V(70, 118, -40), 6, 2.4 } },
		{ { V(130, 330, -80), wrist(1, 1), 11, 5 }, { V(70, 230, -60), V(-20, 120, -44), 7, 2.6 } },
		{ { V(-210, 380, -60), wrist(-1, 1.2), 12, 6 }, { V(230, 400, -60), wrist(1, 1.2), 12, 6 } },
		{ { V(-90, 340, -60), wrist(-1, 0.95), 9, 4 }, { V(100, 340, -60), wrist(1, 0.95), 9, 4 }, { V(10, 330, -50), Kit.HUB + V(0, 18, 4), 8, 3.4 } },
	}

	------------------------------------------------ him
	f.steps(0, K.press, 0.36, "treeWindA", "treeWindB")
	function f.come(T)
		me.Feet = w.Space * CF(0, 0, 37.5 + 5.5 * (K.press - T))
		me.Look = w.P(2, 4, 26)
		me.Extra = { Neck = V(0.05 * math.sin(T * 37), 0, 0), Waist = V(0, 0, 0.05 * math.sin(T * 23)) }
	end
	f.pose(f.part, "treeWindA", nil, true)
	f.pose(HIT[1], "treeJolt", 0.06)
	f.pose(HIT[1] + 0.42, "treeEarsLow", 0.16)
	f.pose(count, "treeCountA", nil, true)
	for i = 0, 2 do
		f.pose(count + 0.2 + 0.24 * i, "treeCountB", 0.07)
		f.pose(count + 0.32 + 0.24 * i, "treeCountA", 0.08)
	end
	f.pose(count + 0.92, "treeHuh", 0.16)
	f.pose(HIT[2], "treeJolt", 0.05)
	f.pose(HIT[2] + 0.4, "treeEarsLow", 0.14)
	f.pose(last, "treeEars", nil, true)
	f.pose(last + 0.75, "treeEarsOff", 0.3)
	f.pose(last + 1.42, "treeEars", 0.08)

	------------------------------------------------ the frame
	f.sky(K.gong, f.old, dimmed(f.old, 0.65, DEEP), 0.4)
	for i, t in HIT do
		f.sky(t, f.new, nil, 0.02)
		f.sky(t + 0.16, f.new, if i < #HIT then dimmed(f.new, 0.58, DEEP) else nil, 0.55)
	end
	local stage, struck, SHARES = 0, 0, { Wings.STEPS[f.old], Wings.STEPS[f.old] + 2 / 49, Wings.STEPS[f.old] + 4 / 49, Wings.STEPS[f.old] + 6 / 49, w.to }
	function f.play(T, q)
		q.own = T < K.gong
		q.back = if T < K.gong then q.back else 6 + 1.5 * math.sin(T * 2.1)
		q.k = if T < count then q.k elseif T < far then 1 elseif T < low then 1.2 elseif T < last then 0.95 else 0.85
		local n = 0
		for i, t in HIT do
			n = if T >= t then i else n
		end
		if n + 1 ~= stage then -- in every stroke another piece of them is the new one
			stage = n + 1
			S.wings.Rig.Set(SHARES[stage])
			S.wings.Hang()
		end
		local t = HIT[n] or -9
		local k = Kit.dying(T, t, 4.2) * (if T - t < 0.3 then 0.8 + 0.2 * math.cos((T - t) * 60) else 1)
		local rest = if T < K.gong then 1 elseif n == 0 then 1 - 0.55 * smooth(span(T, K.gong, HIT[1])) elseif n < #HIT then 0.38 else smooth(span(T, t, t + 0.7))
		for _, g in S.wings.guis do
			g.Brightness = 1.15 * rest + 0.95 * k * (1 - 0.5 * rest)
		end
		q.glow = 0.4 + 0.6 * k
		q.tone = smooth(span(T, HIT[1], HIT[1] + 0.2))
		-- the bolt itself: half a second
		bolts.live = T >= first and T < last + 0.1
		if n ~= struck then
			struck = n
			table.clear(bolts.cf)
			for i = 1, bolts.n do
				bolts.cf[i] = AWAY
			end
			local at = 1
			for i, b in STRUCK[n] or {} do
				bolt(f, bolts, at, b[3], b[1], b[2], b[4], 10 * n + i)
				at += b[3]
			end
		end
		local seen = if n > 0 and T - t < 0.5 then math.clamp(1.25 * Kit.dying(T, t, 3) * (if T - t > 0.1 and T - t < 0.16 then 0.35 else 1), 0, 1) else 0
		if seen ~= f.seen then
			f.seen = seen
			for _, p in bolts.p do
				p.Transparency = 1 - seen
			end
		end
		-- him
		local hop = 1.5 * math.sin(math.pi * span(T, t, t + 0.34))
		if T >= K.gong and T < count then
			me.Feet = w.Space * CF(-4, hop, 40)
			me.Look = w.P(-20, 90, 0)
			q.lamp, q.power, q.color = me.Root.Position + V(6, 5, 3), 0.6 + 1.6 * k, BOLT
		elseif T >= count and T < far then
			me.Feet = w.Space * CF(0, hop, 76) * ANG(0, math.pi - 0.25, 0)
			me.Grounded = hop <= 0
			me.Look = if T < count + 0.85 then nil elseif T < HIT[2] then w.P(-6, 22, 100) else w.P(8, 30, 40)
			q.lamp, q.power, q.range, q.color = w.P(-4, 8, 85), 1.7 + 0.8 * k, 24, BOLT
		elseif T >= far and T < last then
			me.Feet = w.Space * CF(-2.6, 0, 88)
			me.Look = w.P(0, 60, 0)
			q.lamp, q.power, q.range, q.color = w.P(-8, 6, 82), 0.8 + 1.4 * k, 20, BOLT
		elseif T >= last then
			me.Feet = w.Space * CF(0, 0, 94) * ANG(0, math.pi + 0.12, 0)
			me.Look = if T < last + 0.4 then w.P(-14, 9, 104) elseif T < last + 0.75 then w.P(16, 9, 104) elseif T < last + 1.42 then w.P(0, 18, 120) else w.P(2, 5, 110)
			q.lamp, q.power, q.range, q.color = w.P(4, 8, 102), 1, 20, BOLT
			local jump = span(T, last + 1.42, last + 1.62)
			me.Extra = { RootDrop = V(0.25 * math.sin(math.pi * jump), 0, 0) }
		end
	end

	------------------------------------------------ the sounds, what flies about
	f.sound(0, "CueThunder", { Land = HIT[4] })
	f.sound(0.05, "StormGust", { Volume = 0.8 })
	f.sound(1.3, "WhooshLow", { Volume = 0.6 })
	for i = 0, 5 do -- what the wind tears off, past him
		f.act(0.1 + 0.26 * i, function()
			FX.Chunks({ At = w.P(6 * math.sin(i * 2.6), 3 + 2 * math.cos(i * 1.7), 24), N = 4, R = 4, Dir = V(0.1, 0.05, 1), Spread = 0.22, Speed = 62, Size = { 0.25, 0.8 }, Life = 0.9, G = 5, Colors = { rgb(104, 204, 84), rgb(156, 130, 230), rgb(226, 226, 255) }, Near = 3 })
		end)
	end
	for i, t in HIT do
		f.cue(t, { Sfx = "BoltStrike", Opts = { Volume = if i == 4 then 1 else 0.8 }, Shake = { if i == 4 then 1.6 else 1, 0.5 }, Do = function()
			w.pulse = 1
			w.Flash(BOLT, 0.2)
			for _, b in STRUCK[i] do
				FX.Burst("TreeBolt", function()
					return FXKit.layers(R.embers(26, 90), R.twinkles(10))
				end, w.Space * b[2], BOLT, 1)
			end
		end })
	end
	f.sound(HIT[1] + 0.1, "HitThunder1", { Volume = 0.8 })
	f.sound(HIT[2] + 0.02, "HitThunder2", { Volume = 0.8 })
	f.sound(HIT[3] + 0.3, "HitThunder1", { Volume = 0.7, Pitch = 0.9 })
	f.sound(HIT[4] + 0.02, "HitBoom")
	f.sound(HIT[4] + 0.1, "HitThunder2", { Volume = 0.9, Pitch = 0.85 })
	f.sound(HIT[4], "WingUnfurl", { Volume = 0.8 })
	for i = 0, 2 do
		f.sound(count + 0.2 + 0.24 * i, "TimingTick", { Volume = 0.6, Pitch = 1 + 0.14 * i })
	end
	f.sound(last + 1.36, "HitThunder1", { Volume = 0.3, Pitch = 1.25 })

	------------------------------------------------ the lens
	f.shot(0, { Cam = { V(-4.4, 1.3, 31.6), V(-3.4, 1.7, 30.6) }, Look = { V(0, 4, 46), V(0.2, 4.3, 37) }, Mm = { 30, 26 }, Hand = 0.8, Roll = { -4, 3 }, Ease = "Linear", Grade = { Tint = f.W0.Tint, Contrast = 0.14, Saturation = 0, In = 0.2 } })
	f.shot(first, { Cam = { V(7.6, 1.8, 74), V(6.6, 2.4, 69) }, Look = { V(-1, 22, 20), V(-1, 34, 0) }, Mm = { 21, 15 }, Hand = 0.5, Ease = "Out", Grade = { Tint = f.W1.Tint, Contrast = 0.14, Saturation = 0.05, In = 0.3 } })
	f.shot(count, { Cam = { V(-3.4, 4.9, 84), V(-3.6, 4.4, 87) }, Look = { V(0.2, 4.5, 76), V(1.2, 5.3, 76) }, Mm = { 36, 21 }, Hand = 0.3, Ease = "In" })
	f.shot(far, { Cam = { V(60, 6, 330), V(52, 8, 326) }, Look = { V(0, 122, -40), V(0, 124, -40) }, Mm = { 20, 20 }, Hand = 0.3, Ease = "Linear" })
	f.shot(low, { Cam = { V(3.4, 1.4, 97), V(4.4, 2, 102) }, Look = { V(-2, 12, 60), V(-1, 40, 0) }, Mm = { 26, 15 }, Hand = 0.5, Ease = "Out", Roll = { 5, 0 } })
	f.shot(last, { Cam = { V(-1.6, 5.4, 102.4), V(-2.4, 5, 105) }, Look = { V(0.3, 4.2, 94), V(0.6, 6.4, 92) }, Mm = { 28, 18 }, Hand = 0.3, Ease = "InOut" })
end

------------------------------------------------------------------------------------------------------------ 5: they burn down to one ember

-- He throws it in from the path like a pitcher and steers it on its way with his whole body; then it burns up the bough as a fuse does
OPEN[5] = function(f)
	local w, me, FX, K, B, M = f.w, f.me, f.FX, f.K, f.B, f.M
	local throw, hit, AT = 2.02, 2.54, V(-0.4, 0, 38)
	K.sink, K.hush, K.beat = hit, hit + 0.02, 2.72
	f.pose(K.press, "treeWind", nil, true)
	f.pose(throw - 0.08, "treePitch", 0.09)
	f.pose(throw + 0.12, "treeSteerL", 0.12)
	f.pose(throw + 0.32, "treeSteerR", 0.13)
	f.pose(hit + 0.03, "treeSafe", 0.08)
	f.pose(f.part, "treePress", nil, true)
	local way, INTO = nil, V(1.6, 18, 10.2)
	local FLAME, SPARK = rgb(255, 122, 30), rgb(255, 214, 120)
	-- twelve flames round the medal's rim, one after the other, as on a gas ring: two wedges back to back (their tip leans upwards), and a small bright pair before them
	local ring = f.prop(48, { Shape = Enum.PartType.Wedge, Material = Enum.Material.Neon, Color = rgb(255, 84, 20) })
	for i = 25, 48 do
		ring.p[i].Color = rgb(255, 126, 62)
	end
	local glow = Instance.new("Highlight") -- the wood glows from inside
	glow.Adornee, glow.FillColor, glow.FillTransparency, glow.OutlineTransparency, glow.DepthMode, glow.Enabled = B.rope, FLAME, 1, 1, Enum.HighlightDepthMode.Occluded, false
	glow.Parent = w.Folder
	table.insert(f.made, glow)
	function f.left()
		glow.Enabled = false
	end
	function f.give(T, q)
		local hop = 0.9 * math.sin(math.pi * span(T, hit + 0.03, hit + 0.3))
		me.Feet, me.Grounded = w.Space * CF(AT + V(0, hop, 0)), hop <= 0
		me.Look = nil
		if T < K.ride then
			local p, dir = nil, nil
			if T < throw then
				p = w.Space:PointToObjectSpace(me.Hand.Position) + V(0, 0.5, -0.4)
			else
				way = way or Sets.Curve({ w.Space:PointToObjectSpace(me.Hand.Position), V(-0.6, 9.6, 29), V(1.6, 12.4, 21), V(2.2, 15.4, 14), INTO })
				p, dir = way(span(T, throw, hit))
				me.Look = w.Space * p
			end
			local k = 1 - smooth(span(T, hit, hit + 0.08))
			hold(f, if k > 0 then CF(p) * (if dir then ANG(-16 * (T - throw), 0.3, 0) else ANG(0, math.pi - 0.1, 0)) else nil, HELD * 1.1 * math.max(k, 0.05))
			f.burn(q, if T < hit then p + V(0, 0.2, 0.9) else V(2, 13, 17), nil, if T < hit then 0.6 else 0.5 + 1.4 * Kit.dying(T, hit, 3))
			q.range = if T < hit then 14 else 40
			if T >= throw and T < hit then
				f.spit(p, dir, { SPARK, FLAME, f.light })
			end
			return
		end
		hold(f)
		me.Look = w.Space * M
		local u = f.ride(T)
		Kit.thread(B, u * B.Long)
		glow.Enabled = T < K.gong + 0.2
		glow.FillTransparency = 1 - 0.45 * smooth(span(T, K.ride, K.gong)) * (0.85 + 0.15 * math.sin(T * 34)) * (1 - span(T, K.gong, K.gong + 0.2))
		local p, dir = B.At(math.min(u * 1.05, 1))
		p = (p + V(0, 3, 7)):Lerp(M + V(0, 9, 8), smooth(span(u, 0.86, 1)))
		f.burn(q, p, if T < K.gong then dir else nil, 1.4)
		if T < K.gong and T > (f.spat or 0) + 0.045 then
			f.spat = T
			FX.Chunks({ At = w.Space * p, N = 5, R = 1.5, Dir = V(0, 0.6, 0.5), Spread = 1.1, Speed = 46, Size = { 0.4, 1.3 }, Life = 0.45, G = 70, Colors = { SPARK, FLAME, f.light }, Glow = true, Cool = FLAME, Near = 4 })
		end
		local lick = if w.Calm then 1 else T
		for i = 1, 12 do
			local on = Kit.thrown(span(T, 3.62 + 0.024 * i, 3.76 + 0.024 * i))
			local at = B.medal:GetPivot() * CF(0, -20, 5.6) * ANG(0, 0, -i * math.pi / 6)
			local high, lean = (if i % 2 == 0 then 8.4 else 5.8) * (1 + 0.22 * math.sin(lick * 23 + i * 2.6)) * on, 0.26 * math.sin(lick * 15 + i * 1.9) - 0.66 * math.sin(i * math.pi / 6)
			for j = 0, 1 do
				local wide, h = 6.6 - 3 * j, high * (1 - 0.42 * j)
				for s = 0, 1 do -- the half on one side of its tip, and the other
					local e, part = 24 * j + 12 * s + i, wide / 2 * (if s == 0 then 1 + lean else 1 - lean)
					ring.p[e].Size = V(1.6, math.max(h, 0.05), part)
					ring.cf[e] = if on > 0.02 then at * CF((s - 0.5) * (wide - part), 11.6 + h / 2, 0.5 * j) * ANG(0, (0.5 - s) * math.pi, 0) else AWAY
				end
			end
		end
	end
	f.shot(K.press, { Cam = { V(-7.6, 1.4, 29.8), V(-6.4, 2, 30.4) }, Look = { V(-0.5, 5.3, 38), V(-0.5, 4.9, 38) }, Mm = { 25, 24 }, Hand = 0.3, Ease = "InOut", Grade = { Tint = f.W0.Tint, Contrast = 0.12, Saturation = 0.08, In = 0.2 } })
	local back = (Kit.HUB - M).Unit
	local lens = M - V(back.X, 0, back.Z) * 26 + V(0, 25, 34)
	f.shot(K.ride, { Cam = { lens, lens + V(0, -2, -3) }, Look = { M + back * 40, M + back * 9 }, Mm = { 20, 22 }, Hand = 0.4, Ease = "InOut" })

	f.sound(K.press, "ClothRush", { Volume = 0.5 })
	f.sound(throw - 0.02, "WhooshFast", { Volume = 0.9 })
	f.sound(throw + 0.1, "WhooshBy", { Volume = 0.5, Land = 0.3 })
	f.into(INTO, { Sfx = "HitMagic", Shake = { 0.7, 0.3 } })
	f.sound(hit, "HitMetal", { Volume = 0.35, Pitch = 1.5 })
	f.sound(K.ride - 0.02, "EmbersLoop", { Volume = 1.2, For = 1 })
	f.sound(K.ride, "FireWings", { Volume = 0.5, Pitch = 1.3 })
	f.sound(3.62, "ForgeWhoomph", { Volume = 0.6, Pitch = 1.3 })
end

LOOK[5] = function(f)
	local w, S, me, FX, K = f.w, f.S, f.me, f.FX, f.K
	local FLAME, SPARK, SOOT = rgb(255, 122, 30), rgb(255, 214, 120), rgb(74, 58, 72)
	local burn, dark, flare, last = 4.15, 6.45, 9.35, 11.1
	local CATCH, BREATH = 7.3, { 8.0, 8.75 }
	f.last = last
	local old, new = feathers(S.wings, f.old), feathers(f.second(), f.new)
	local EDGES = { { 1, WHITE }, { 0.4, rgb(255, 214, 190) }, { 0.16, FLAME }, { 0.04, SPARK }, { 0, FLAME } }
	for _, e in old do
		(if e.bone then climb else wipe)(f, e, if e.bone then { WHITE, WHITE, rgb(255, 170, 110) } else EDGES)
		e.Set(1)
		e.t = burn + 0.15 + (if e.bone then 1.25 else 1.05 * (1 - e.out))
	end
	for _, e in new do
		(if e.bone then climb else wipe)(f, e, if e.bone then nil else EDGES)
	end

	------------------------------------------------ him
	f.pose(0, "flight", 0.01)
	f.pose(1.08, "treeLand", 0.16)
	f.pose(1.5, "treeWalkA", 0.2)
	local FROM, OVER, DOWN = V(30, 44, 170), V(10, 7, 96), V(0, me.StandY + 0.2, 49)
	function f.come(T)
		local u = 1 - (1 - math.min(T / 1.12, 1)) ^ 1.5
		if u < 1 then
			local p = FROM:Lerp(OVER, u):Lerp(OVER:Lerp(DOWN, u), u)
			local way = (OVER:Lerp(DOWN, u) - FROM:Lerp(OVER, u)).Unit
			me.Flying, me.Grounded = true, false
			me:FlyAt(w.Space * p, w.Space:VectorToWorldSpace(way), 0.35 * math.sin(math.pi * u), 58 - 50 * smooth(span(u, 0.72, 1)))
		else
			me.Feet = w.Space * CF(0, 0, 49 - 9 * (1 - (1 - span(T, 1.12, K.press)) ^ 2))
		end
		me.Look = w.P(-3, 5, 32)
		me:Mode(if T < 0.95 then "fly" elseif T < 1.3 then "flare" else "idle")
	end
	f.pose(dark, "treeCatch", nil, true)
	f.pose(CATCH + 0.25, "treeInhale", 0.35)
	for _, t in BREATH do
		f.pose(t, "treeBlow", 0.14)
		f.pose(t + 0.42, "treeInhale", 0.24)
	end
	f.pose(flare - 0.1, "treeLetGo", 0.12)
	f.pose(flare + 0.75, "treeBehold", 0.4)
	f.pose(last, "treeFinger", nil, true)
	f.pose(last + 0.5, "treePuff", 0.2)
	f.pose(last + 1.15, "treeCool", 0.3)
	local AT = V(0, 0, 86)

	------------------------------------------------ ash, the ember, flames that run along the feathers
	local rng, flakes = Random.new(3), {}
	local ash = f.pool(34, { Color = rgb(206, 198, 200) })
	for i = 1, ash.n do
		flakes[i] = { x = rng:NextNumber(-8, 8), z = rng:NextNumber(-9, 3.4), y = rng:NextNumber(0, 15), v = rng:NextNumber(1.6, 2.7), s = rng:NextNumber(0.5, 1.4), a = rng:NextNumber(0, 6) }
		local s = rng:NextNumber(0.12, 0.34)
		ash.p[i].Size = V(s, s * 0.35, s)
		ash.p[i].Color = rgb(206, 198, 200):Lerp(SOOT, rng:NextNumber(0, 0.4))
	end
	local cap, CAP = f.pool(16, {}), {} -- it settles on his hair and shoulders
	for i, p in cap.p do
		local hair, side = i > 10, if i % 2 == 0 then 1 else -1
		CAP[i] = { if hair then "Head" else "UpperTorso", if hair then V(rng:NextNumber(-0.4, 0.4), 0.6, rng:NextNumber(-0.4, 0.2)) else V(side * rng:NextNumber(0.42, 0.95), 0.52, rng:NextNumber(-0.45, 0.3)), Vector3.one * rng:NextNumber(0.1, 0.24), ANG(i, i * 2, i * 3) }
		p.Color = rgb(206, 198, 200):Lerp(SOOT, rng:NextNumber(0, 0.5))
	end
	local ember = f.pool(1, { Material = Enum.Material.Neon, Color = FLAME, Size = V(0.34, 0.26, 0.3) })
	local runs = { FX.Fire(2, { Size = 13, Color = FLAME, Wake = 0.5, Smoke = SOOT }), FX.Fire(3, { Size = 13, Color = FLAME, Wake = 0.5, Smoke = SOOT }) }
	local spark = FX.Fire(4, { Size = 0.5, Color = FLAME, Wake = 0.4 })
	local ASIDE = w.Space:VectorToWorldSpace(V(-0.9, -0.35, -0.5)) -- his breath drives the flame off to the side, his face stays free

	------------------------------------------------ the frame
	f.sky(burn, f.old, dimmed(f.old, 0.75, rgb(196, 104, 64)), 0.6)
	f.sky(burn + 1.5, f.old, dimmed(f.old, 0.3, SOOT), 0.8)
	f.sky(flare, f.new, dimmed(f.new, 0.55, SOOT), 0)
	f.sky(flare + 0.12, f.new, nil, 0.9)
	function f.play(T, q)
		q.own = T < K.gong
		q.back = if T < K.gong then q.back else 8 + 2 * math.sin(T * 1.6)
		q.k = if T < dark then q.k elseif T < last then 1 else 0.85
		q.first, q.second = T < dark, T >= flare
		if T >= K.gong and T < dark then
			for _, e in old do
				e.Set(1 - smooth(span(T, e.t, e.t + 0.95)))
			end
			for i, r in runs do
				local e = old[#old - 1 - (i - 1) * 5]
				r.Set(on(e, math.max(e.u, 0.05)), T > burn + 0.2 and e.u > 0.06, V(0, -1, 0))
			end
			S.wings.rays.ImageTransparency = 1
		elseif T >= dark and not f.out then
			f.out = true
			for _, r in runs do
				r.Set(w.P(0, 0, 0), false)
			end
		end
		q.glow = if T < burn then 1 elseif T < flare then 1 - 0.85 * smooth(span(T, burn + 1, dark)) else span(T, flare, flare + 0.6)
		if T >= flare then
			local up = span(T, flare + 0.1, flare + 1.25)
			q.at += V(0, -250 * (1 - Kit.thrown(up)), 0)
			for _, e in new do
				e.Set(if e.bone then span(T, flare + 0.1, flare + 0.5) * 1.2 else smooth(span(T, flare + 0.15 + 0.5 * e.out, flare + 0.85 + 0.5 * e.out)))
			end
			for _, g in S.next.guis do
				g.Brightness = 1.15 + 0.5 * Kit.dying(T, flare, 1.6)
			end
		end
		-- the ash, the ember
		ash.live = T >= dark - 0.1 and T < flare + 0.3
		if ash.live then
			local breath = 0
			for _, t in BREATH do
				breath += Kit.dying(T, t + 0.05, 4)
			end
			for i, a in flakes do
				local y = (a.y - a.v * (T - dark)) % 15
				ash.cf[i] = w.Space * CF(AT + V(a.x + a.s * math.sin(T * 1.7 + a.a), y, a.z + 0.7 * breath)) * ANG(T * a.v, a.a + T, 0.4)
			end
			if T >= flare then
				table.clear(ash.cf)
				for i = 1, ash.n do
					ash.cf[i] = AWAY
				end
			end
		end
		if T >= K.gong and T < dark then
			me.Feet = w.Space * CF(0, 0, 60)
			me.Look = w.P(0, 90, 0)
		elseif T >= dark and T < last then
			me.Feet = w.Space * CF(AT) * ANG(0, math.pi, 0)
			me.Look = if T < CATCH - 0.35 then w.P(1.5, 9.4, AT.Z + 8) elseif T < CATCH + 0.2 then me.Hand.Position elseif T < flare then w.P(-0.3, 4, AT.Z + 6) elseif T < flare + 0.6 then w.P(0, 11, AT.Z + 9) else nil
			q.color, q.range = FLAME:Lerp(SPARK, 0.45), 14
			local glow = 0.35 * span(T, CATCH - 0.4, CATCH)
			for i, t in BREATH do
				glow += (0.55 + 0.4 * i) * math.min(span(T, t, t + 0.16), 1 - 0.75 * span(T, t + 0.25, t + 0.8))
			end
			q.lamp, q.power = ember.p[1].Position + w.Space.LookVector * -0.5, 0.4 + glow
			if T >= flare then
				q.lamp, q.power, q.range = w.P(3, 8, AT.Z + 7), 1.1, 22
			end
		elseif T >= last then
			me.Feet = w.Space * CF(2.6, 0, 95) * ANG(0, math.pi / 2 + 0.2, 0)
			me.Look = if T < last + 1.2 then w.P(-20, 4.6, 98) else w.P(-1, 4, 112)
			q.lamp, q.power, q.range, q.color = w.P(-2, 6, 102), 1.1, 20, SPARK
		end
	end
	function f.late(_, film)
		local T = film.T
		if T >= dark - 0.1 and T < flare + 0.8 then
			local l = me.Model:FindFirstChild("LeftHand")
			local palm = me.Hand.Position
			if l and T >= CATCH + 0.25 then
				palm = palm:Lerp((palm + l.Position) / 2, smooth(span(T, CATCH + 0.25, CATCH + 0.55)))
			end
			palm += V(0, 0.36, 0)
			local u = span(T, dark + 0.05, CATCH)
			local p = if T < CATCH then palm + V(1.6 * math.sin(u * 7) * (1 - u), 9 * (1 - u) ^ 1.2, 1.2 * math.cos(u * 6) * (1 - u)) else palm
			local up = span(T, flare, flare + 0.8)
			p += V(0, 60 * up * up, -90 * up * up)
			ember.p[1].CFrame = CF(p) * ANG(T * 2, T * 3, 0)
			ember.p[1].Color = FLAME:Lerp(SPARK, 0.8 * math.max(Kit.dying(T, BREATH[1] + 0.1, 2.2), Kit.dying(T, BREATH[2] + 0.1, 1.2)))
			spark.Set(p, T >= BREATH[1] and up < 1, if T < flare then ASIDE else V(0, 1, 0))
			for i, c in CAP do
				local limb = me.Model:FindFirstChild(c[1])
				local k = smooth(span(T, dark + 0.1 * i, dark + 0.1 * i + 0.3))
				cap.cf[i] = if limb and k > 0 and T < flare then limb.CFrame * CF(c[2] * limb.Size) * c[4] else AWAY
				cap.p[i].Size = c[3] * math.max(k, 0.05)
			end
			workspace:BulkMoveTo(cap.p, cap.cf, Enum.BulkMoveMode.FireCFrameChanged)
		elseif T >= flare + 0.8 and not f.gone then
			f.gone = true
			ember.p[1].CFrame = AWAY
			spark.Set(w.P(0, 0, 0), false)
		end
	end

	------------------------------------------------ the sounds, what flies about
	f.sound(0, "CueEpic", { Land = flare + 0.15 })
	f.sound(0, "RainLoop", { Volume = 0.6, For = K.gong })
	f.sound(0.1, "WhooshBy", { Land = 0.8 })
	f.cue(1.1, { Sfx = "BodyThud", Opts = { Volume = 0.8 }, Shake = { 0.6, 0.25 }, Do = function()
		FX.Dust({ At = me.Feet.Position + V(0, 0.4, 0), N = 12, R = 1, Out = 24, S0 = 1.2, S1 = 4.6, Life = 0.8, Color = f.W0.Cloud, Alpha = 0.45 })
	end })
	f.sound(1.02, "WingFlapBig", { Volume = 0.8 })
	f.act(K.gong, function()
		FX.Air(nil) -- the rain stops
	end)
	f.cue(burn + 0.15, { Sfx = "ForgeWhoomph", Shake = { 0.9, 0.5 } })
	f.sound(burn + 0.2, "FireWings", { Volume = 0.9 })
	f.sound(burn + 0.2, "EmbersLoop", { For = 2 })
	for i = 0, 13 do
		f.act(burn + 0.3 + 0.14 * i, function()
			for j = 1, 2 do
				local e = old[(i * 7 + j * 5) % #old + 1]
				if e.u and e.u > 0.1 and e.u < 0.95 then
					FX.Burst("TreeSmoulder" .. j, function()
						return FXKit.layers(R.embers(22, 40), Sets.Flutter(TX.ember, 6, 4, 30))
					end, on(e, e.u), FLAME, 1)
				end
			end
		end)
	end
	f.sound(dark - 0.15, "Hush", { For = 1, To = 0.3 })
	f.sound(dark + 0.2, "WindHiss", { Volume = 0.4, For = 2 })
	f.sound(CATCH, "CrystalPing", { Volume = 0.5, Pitch = 0.8 })
	for i, t in BREATH do
		f.sound(t - 0.34, "BreathIn", { Volume = 0.6 + 0.2 * i })
		f.cue(t + 0.04, { Sfx = "BreathPuff", Do = function()
			FX.Burst("TreeBreath", function()
				return FXKit.layers(R.embers(14, 14), Kit.glints(8))
			end, ember.p[1].Position, FLAME, 1)
		end })
	end
	f.sound(flare - 0.5, "RiserReverse", { Volume = 0.6, Land = 0.5 })
	f.cue(flare + 0.02, { Sfx = "ForgeWhoomph", Shake = { 1.3, 0.8 }, Do = function()
		w.pulse = 1
		w.Flash(SPARK, 0.2)
		S.wings.burst = { t = 0, secs = 1, color = FLAME }
		FX.Burst("TreeFlare", function()
			return FXKit.layers(R.embers(50, 40), R.twinkles(12))
		end, me.Hand.Position, FLAME, 1)
		for side = -1, 1, 2 do
			FX.Burst("TreeUp" .. side, function()
				return FXKit.layers(R.embers(60, 150), Kit.torn(5, 8))
			end, w.P(side * 60, 14, -20), FLAME, 1)
		end
	end })
	f.sound(flare + 0.05, "HitBoom", { Volume = 0.8 })
	f.sound(flare + 0.1, "FireWings")
	f.sound(flare + 0.2, "WingUnfurl")
	f.sound(flare + 0.7, "ChoirHit", { Volume = 0.8 })
	f.sound(last + 0.2, "BreathIn", { Volume = 0.5 })
	f.cue(last + 0.62, { Sfx = "BreathPuff", Opts = { Volume = 0.8, Pitch = 1.1 } })
	for i = 0, 3 do -- the smoke off his finger
		f.act(last + 0.1 + 0.2 * i, function()
			local blown = w.Film.T > last + 0.6
			FX.Dust({ At = me.Hand.Position + V(0, 0.7, 0), N = 6, R = 0.1, Out = if blown then 9 else 1.6, S0 = 0.25, S1 = if blown then 1.7 else 0.9, Life = 0.8, Color = rgb(214, 206, 210), Alpha = 0.45, Rise = 3, Dir = if blown then V(-1, 0.25, 0.1) else V(0, 1, 0), Spread = 0.25 })
		end)
	end

	------------------------------------------------ the lens
	f.shot(0, { Cam = { V(-7.4, 1.6, 34), V(-5.6, 2, 32.6) }, Look = function()
		return me.Root.Position + V(0, 0.6, 0)
	end, Mm = { 40, 22 }, Hand = 0.4, Ease = "Out", Grade = { Tint = f.W0.Tint, Contrast = 0.12, Saturation = 0.05, In = 0.2 } })
	f.shot(burn, { Cam = { V(98, 74, 250), V(74, 60, 226) }, Look = { V(0, 112, -40), V(0, 96, -40) }, Mm = { 20, 21 }, Hand = 0.35, Ease = "Linear", Roll = { 4, 0 }, Grade = { Tint = rgb(255, 226, 206), Contrast = 0.12, Saturation = 0.16, In = 0.5 } })
	f.shot(dark, { Cam = { AT + V(-3.6, 4.4, 9), AT + V(-1.5, 5.2, 6.2) }, Look = { AT + V(0.4, 5.2, 0), AT + V(0, 4.3, 0.2) }, Mm = { 26, 35 }, Hand = 0.25, Ease = "InOut", Grade = { Tint = rgb(236, 222, 232), Contrast = 0.12, Saturation = -0.1, In = 0.3 } })
	f.shot(flare, { Cam = { AT + V(1.4, 2.4, 9.4), AT + V(2.4, 2, 19) }, Look = { AT + V(0, 6, 0), V(0, 58, -10) }, Mm = { 22, 15 }, Hand = 0.4, Ease = "Out", Grade = { Tint = f.W1.Tint, Contrast = 0.12, Saturation = 0.14, In = 0.2 } })
	f.shot(last, { Cam = { V(-0.6, 3.6, 102.6), V(-1.4, 1.9, 106) }, Look = { V(1.6, 4.5, 95), V(0.6, 8.6, 92) }, Mm = { 27, 16 }, Hand = 0.2, Ease = "InOut" })
end

------------------------------------------------------------------------------------------------------------ 6: frozen, one crack

-- a line of light along the points a, that grows from its first to its last; its blocks are those from number `first` of the pool on
local function crack(f, pool, first, a, wide)
	local long, at = 0, {}
	for i = 1, #a - 1 do
		at[i] = long
		long += (a[i + 1] - a[i]).Magnitude
	end
	return function(u)
		for i = 1, #a - 1 do
			local n = (a[i + 1] - a[i]).Magnitude
			local k = math.clamp((u * long - at[i]) / n, 0, 1)
			local p = pool.p[first + i - 1]
			if k > 0 then
				p.Size = V(wide, wide, n * k + wide * 0.6)
				pool.cf[first + i - 1] = f.w.Space * CFrame.lookAt(a[i]:Lerp(a[i + 1], k / 2), a[i + 1])
			else
				pool.cf[first + i - 1] = AWAY
			end
		end
	end, first + #a - 1
end

-- Too hot to hold: from one hand to the other, seen from above, and a kick; then his face looks after it, not the lens
OPEN[6] = function(f)
	local w, S, me, FX, K, B, M = f.w, f.S, f.me, f.FX, f.K, f.B, f.M
	local TOSS, kick, hit, whip = { 1.66, 1.93, 2.2, 2.47 }, 2.55, 2.76, 3.6
	local AT, WATCH = V(0, 2, 25), V(0, 0, 36) -- on the second step; where the next picture has him
	K.sink, K.hush, K.beat = hit, hit + 0.01, 2.82
	f.pose(K.press, "treeJugR", nil, true)
	f.pose(TOSS[2] - 0.05, "treeJugL", 0.12)
	f.pose(TOSS[3] - 0.05, "treeJugR", 0.12)
	f.pose(TOSS[4] - 0.05, "treeBoot", 0.09)
	f.steps(K.ride, whip, 0.12, "treeFingers", "treeFlap")
	local INTO, HEAD = V(1.6, 18, 10.2), WATCH + V(0, 4.6, 0)
	local EYE, TURN = M - HEAD, 0.45 * math.atan2(HEAD.X - M.X, HEAD.Z - M.Z) -- where he looks in the end, and how far his body turns there
	EYE = V(EYE.X, 0.45 * EYE.Magnitude, EYE.Z - 20).Unit
	local up = Sets.Curve({ AT + V(0.7, 1.6, -2.6), V(1.3, 9, 20.6), V(2.2, 14.6, 17.2), INTO })
	function f.give(T, q)
		if T < K.ride then
			local n = 1
			for i, t in TOSS do
				n = if T >= t then i else n
			end
			local hop = if T < TOSS[4] then 0.5 * math.sin(math.pi * span(T, TOSS[n], TOSS[n] + 0.29)) else 0
			me.Feet, me.Grounded = w.Space * CF(AT + V(0, hop, 0)), hop <= 0
			local p, dir = nil, nil
			if T < TOSS[4] then
				local u = span(T, TOSS[n], TOSS[n] + 0.29)
				local s = if n % 2 == 0 then 1 else -1
				p = AT + V(s * (1.9 - 3.8 * u), 4 + 7.6 * 4 * u * (1 - u), -2.2)
			elseif T < kick then
				p = AT + V(1.4 - 0.7 * span(T, TOSS[4], kick), 4 - 2.4 * span(T, TOSS[4], kick), -2.6)
			else
				p, dir = up(span(T, kick, hit)) -- close by the lens
			end
			me.Look = w.Space * (p + V(0, if T < kick then 1.5 else 0, 0))
			local k = 1 - smooth(span(T, hit, hit + 0.08))
			hold(f, if k > 0 then CF(p) * ANG(-2.2 + 0.5 * math.sin(T * 11), 0, 0) * ANG(0, 0, 1.2 * math.sin(T * 7)) else nil, HELD * 0.88 * math.max(k, 0.05))
			f.burn(q, if T < hit then p + V(0, -0.5, -0.8) else INTO + V(0, 0, 7), nil, 0.9 + 0.9 * Kit.dying(T, hit, 3))
			if T < hit then
				f.spit(p, dir or V(0, -0.6, 0))
			end
			q.range = 16
			return
		end
		hold(f)
		local u = f.ride(T)
		Kit.thread(B, u * B.Long)
		local p, dir = B.At(math.min(u * 1.05, 1))
		p = (p + V(0, 2, 8)):Lerp(M + V(0, 0, 8), smooth(span(u, 0.86, 1)))
		me.Feet = w.Space * CF(WATCH) * ANG(0, TURN * smooth(span(T, K.ride + 0.1, whip)), 0)
		me.Look = w.Space * p
		f.burn(q, p, if T < K.gong then dir else nil, 1.3)
		if T < whip and not w.Calm then -- its light on his face, from where it is
			q.lamp, q.power, q.range, q.color = w.Space * (HEAD + (p - HEAD).Unit * 4.2), 0.35, 16, f.light
		end
		f.swing(ANG(-1.05 * Kit.dying(T, whip + 0.02, 1.4) * math.sin((T - whip) * 13), 0, 0.2 * Kit.dying(T, whip, 2) * math.sin((T - whip) * 17)))
	end
	f.shot(K.press, { Cam = { V(0, 18.6, 16.6), V(0, 17, 16.4) }, Look = { AT + V(0, 7.8, -1), AT + V(0, 6.2, -2) }, Mm = { 38, 32 }, Hand = 0.3, Roll = { -7, 6 }, Ease = "Linear", Grade = { Tint = f.W0.Tint, Contrast = 0.12, Saturation = 0.12, In = 0.2 } })
	local near = if M.X > 20 then -1 else 1
	if not w.Calm then
		f.shot(K.ride, { Cam = { HEAD + V(0.6 * near, 0.6, -5.8), HEAD + EYE * 5 }, Look = { HEAD, HEAD + V(0, 0.3, 0) }, Mm = { 34, 36 }, Hand = 0.25, Ease = "InOut" })
	end
	f.shot(if w.Calm then K.ride else whip, { Blend = 0.16, Cam = { M + V(near * 34, 3, 44), M + V(near * 31, 2, 42) }, Look = M + V(0, 2, 4), Mm = { 27, 28 }, Hand = 0.5, Ease = "Linear" })

	for i = 1, 3 do
		f.cue(TOSS[i] + 0.05, { Sfx = "FeatherPat", Opts = { Volume = 0.9, Pitch = 1 + 0.12 * i } })
		f.sound(TOSS[i] + 0.06, "StaminaSputter", { Volume = 0.3, Pitch = 1.5 })
	end
	f.cue(kick, { Sfx = "Whack", Opts = { Volume = 0.8, Pitch = 1.25 }, Shake = { 0.3, 0.2 } })
	f.sound(kick, "WhooshFast", { Volume = 0.6 })
	f.into(INTO, { Shake = { 0.5, 0.3 } })
	f.sound(K.ride, "IceSkate", { Volume = 0.7, For = 0.8 })
	f.sound(whip, "WhipPan", { Volume = 0.7 })
	f.sound(whip + 0.16, "ChainRattle", { Volume = 0.4 })
end

LOOK[6] = function(f)
	local w, S, me, FX, K = f.w, f.S, f.me, f.FX, f.K
	local ICE, FROST, DEEP = rgb(156, 214, 255), rgb(232, 246, 255), rgb(84, 150, 226)
	local wave, white, eyes, crash, last = 4.15, 5.8, 7.4, 8.45, 10.65
	local CAUGHT, SPLIT, RAN = 5.38, { 7.58, 7.9, 8.18 }, 9.25
	f.last = last
	f.second()

	------------------------------------------------ him
	f.steps(0, K.press, 0.17, "treeHotA", "treeHotB")
	function f.come(T)
		me.Feet = w.Space * CF(0.6 * math.sin(T * 9), 0.8 * math.abs(math.sin(math.pi * T / 0.17)), 49 - 6.5 * T)
		me.Look = if T > 0.5 and T < 1.2 then w.P(-9, 4.6, 40) else w.P(-3, 2.6, 41 - 6.5 * T)
	end
	f.steps(wave, CAUGHT - 0.3, 0.16, "treeFleeA", "treeFleeB")
	f.pose(CAUGHT - 0.24, "treeCaught", 0.16)
	f.steps(crash + 0.02, RAN, 0.15, "treeFleeA", "treeFleeB") -- he runs on from where it stopped him
	f.pose(RAN, "treeBrake", 0.1) -- and looks down at himself
	f.pose(RAN + 0.5, "treeOver", 0.24)
	f.pose(last, "treeShiver", nil, true)
	local STOP, HIGH = V(0, 0, 80), 2.1 -- where it has him, how high in the air

	------------------------------------------------ ice: after him up the path, round him; the crack
	local rng = Random.new(8)
	local field, at = f.pool(44, {}), {}
	for i, p in field.p do
		local z = 14 + 74 * ((i - 0.5) / field.n) ^ 0.9
		local side = if i % 2 == 0 then 1 else -1
		local x = side * (if i % 3 == 0 then rng:NextNumber(1.5, 5) else rng:NextNumber(4.5, 13)) * math.min(1, (112 - z) / 40 + 0.1)
		local s = rng:NextNumber(1.3, 3.6) * (if i % 5 == 0 then 1.5 else 1)
		p.Size, p.Color = V(s * rng:NextNumber(0.7, 1), s * rng:NextNumber(0.9, 1.7), s * rng:NextNumber(0.7, 1)), ICE:Lerp(FROST, 0.75 * rng:NextNumber())
		if math.abs(x) < 6 and z > STOP.Z - 7 then
			x = side * rng:NextNumber(6, 9)
		end
		at[i] = { cf = CF(x, 0, z) * ANG(rng:NextNumber(-0.25, 0.25), rng:NextNumber(0, 3), rng:NextNumber(-0.25, 0.25)), h = p.Size.Y, t = wave + 1.24 * (z - 14) / 66 + rng:NextNumber(0, 0.1), y = if z < 20 then 4 elseif z < 28 then 2 else 0 }
	end
	local block = f.pool(1, { Color = rgb(150, 216, 255), Size = V(8.2, 9.6, 6.2), Alpha = 0.7 })
	local crust = f.pool(19, { Color = FROST }) -- its edges, the shine on its front, icicles, lumps of ice at its foot
	local CRUST = { { V(-2.7, 7.7, 3.16), V(0.42, 2.6, 0.04), 0.35, ANG(0, 0, -0.6) }, { V(-1.9, 7.9, 3.16), V(0.2, 1.7, 0.04), 0.35, ANG(0, 0, -0.6) } }
	for side = -1, 1, 2 do
		for _, c in { { V(4.1 * side, 4.8, 3.1), V(0.28, 9.8, 0.28), 0.1 }, { V(4.1 * side, 4.8, -3.1), V(0.24, 9.8, 0.24), 0.45 }, { V(0, 4.8 + 4.8 * side, 3.1), V(8.4, 0.28, 0.28), 0.1 }, { V(4.1 * side, 9.6, 0), V(0.26, 0.26, 6.2), 0.25 },
			{ V(4.2 * side, 0.6, 3), V(1.7, 1.5, 1.6), 0, ANG(0.3, side, 0.2) }, { V(3 * side, 0.4, 3.7), V(1.1, 1, 1), 0, ANG(0.2, 2 * side, 0.4) } } do
			table.insert(CRUST, c)
		end
	end
	for i, h in { 1.5, 0.9, 1.8, 1.2, 0.8 } do
		table.insert(CRUST, { V(-4.6 + 1.6 * i, 9.6 - h / 2, 3.25), V(0.32, h, 0.32), 0.1, ANG(0, 0.8, 0) })
	end
	for i, p in crust.p do
		p.Size, p.Transparency, p.Color = CRUST[i][2], CRUST[i][3], if CRUST[i][3] == 0 then ICE else FROST
	end
	local line = f.pool(38, { Material = Enum.Material.Neon, Color = rgb(222, 244, 255) })
	local size = w.wide / Wings.Reach(Wings.LOOKS[f.new])
	local a = { V(0, 0.5, 75) }
	for i, z in { 69, 63, 57, 51, 45, 39, 33, 28.6 } do
		a[i + 1] = V((if i % 2 == 0 then 1 else -1) * rng:NextNumber(1, 2.6), 0.5, z)
	end
	for _, p in { V(1, 2.5, 25), V(-1.4, 4.5, 19), V(0.8, 4.5, 11), V(-0.6, 12, 9), V(3, 20, 14.6), V(-3, 28, 15.6), V(3.4, 36, 15.8), V(-1, 44, 14.6), V(0, 54, 8) } do
		table.insert(a, p)
	end
	local grow, n = crack(f, line, 1, a, 1.5)
	local arms = {}
	for side = -1, 1, 2 do
		local b = { V(0, 54, 4) }
		for _, p in { { 0.7, 1.6 }, { 0.2, 3.9 }, { 1.5, 5.4 }, { 1.7, 7 }, { 3.6, 7.3 }, { 5.6, 8.5 }, { 8, 8 }, { 10, 9.6 } } do
			table.insert(b, Kit.HUB + V(side * p[1] * size, p[2] * size, Kit.BACK + 8))
		end
		arms[side], n = crack(f, line, n, b, 2.6)
	end
	local split, SPLITS = f.pool(12, { Material = Enum.Material.Neon, Color = rgb(222, 244, 255) }), {} -- on the front of his block
	do
		local first = 1
		for i, s in { { V(-3.6, 1.6, 0), V(-2.1, 3.4, 0), V(-2.6, 5, 0), V(-1.5, 6.4, 0), V(-2.3, 9.2, 0) }, { V(3.9, 7.6, 0), V(2.6, 6.6, 0), V(3, 4.6, 0), V(1.7, 3, 0), V(2.4, 0.4, 0) }, { V(-3.9, 8.4, 0), V(-2.4, 8.8, 0), V(0, 8.2, 0), V(1.7, 8.9, 0), V(3.9, 8.5, 0) } } do
			for j, p in s do
				s[j] = STOP + p + V(0, 0, 3.12)
			end
			SPLITS[i], first = crack(f, split, first, s, 0.13)
		end
	end
	local cube = f.pool(1, { Color = rgb(108, 190, 255), Size = V(1.25, 1.1, 1.25), Alpha = 0.12 }) -- one stays on his head

	------------------------------------------------ the frame
	local rime = table.clone(f.W1.Light) -- the old world in the light of the new one, and hoar frost in its air
	rime.AtmosphereDensity, rime.AtmosphereColor, rime.AtmosphereDecay = 0.42, rgb(206, 230, 255), rgb(150, 190, 236)
	f.lead = 1.6 -- far things fade into a small picture of the sky that the game paints anew within a second or more: brown walls in the ice else
	f.sky(wave, f.old, rime, 1.5)
	f.sky(white, f.new, rime, 0) -- in the still picture all of it is frozen but the wings
	f.sky(crash, f.new, nil, 0.02)
	function f.play(T, q)
		if f.turned == white then
			f.turned = crash -- the new isles come up with the wings
		end
		q.own = T < K.gong
		q.back = if T < K.gong then q.back elseif T < crash then 20 else 9 + 2 * math.sin(T * 1.6)
		q.k = if T < white then q.k elseif T < last then 1 else 0.85
		q.first, q.second = T < crash, T >= crash
		q.tone = if T < wave + 0.1 then 0 else 1 -- the clouds turn with the frost: painted anew they need up to a second and a half to show it
		q.glow = if T < wave then 1 elseif T < crash then 1 - 0.8 * smooth(span(T, wave, white)) else 1
		-- the frost, row by row
		local u = math.floor(12 * smooth(span(T, wave + 0.1, white)) + 0.5) / 12
		if T < crash and u ~= f.frost then
			f.frost = u
			Sets.Paint(S.ground, f.W0.Ground:Lerp(FROST, u))
		end
		field.live = T >= wave and T < CAUGHT + 0.5 or T >= crash and not f.stands
		if field.live then
			f.stands = T >= crash
			for i, e in at do
				local k = Kit.thrown(span(T, e.t, e.t + 0.2))
				field.cf[i] = if k > 0 then w.Space * CF(0, e.y + e.h * (0.4 * k - 0.5 + 0.1 * math.min(k, 1)), 0) * e.cf else AWAY
			end
		end
		-- round him
		local shut = Kit.thrown(span(T, CAUGHT - 0.02, CAUGHT + 0.14))
		block.live, crust.live = T >= wave and T < crash + 0.1, T >= wave and T < crash + 0.1
		if block.live then
			local on = shut > 0 and T < crash
			block.cf[1] = if on then w.Space * CF(STOP + V(0, 4.8 * shut, 0)) else AWAY
			for i, c in CRUST do
				crust.cf[i] = if on then w.Space * CF(STOP + V(c[1].X, c[1].Y * shut, c[1].Z)) * (c[4] or CFrame.identity) else AWAY
			end
		end
		line.live = T >= white and T < crash + 0.1
		if line.live then
			local on = T < crash
			grow(if on then smooth(span(T, white + 0.2, white + 1.15)) else 0)
			for _, arm in arms do
				arm(if on then span(T, white + 1.1, white + 1.62) else 0)
			end
		end
		split.live = T >= eyes and T < crash + 0.1
		if split.live then
			for i, s in SPLITS do
				s(if T < crash then span(T, SPLIT[i], SPLIT[i] + 0.09) else 0)
			end
		end
		if T >= crash then
			q.k *= 1 + 0.12 * Kit.dying(T, crash, 3) * math.cos((T - crash) * 11)
			local k = 1.15 + 0.7 * Kit.dying(T, crash, 1.8)
			for _, g in S.next.guis do
				g.Brightness = k
			end
		end
		-- him
		if T >= K.gong and T < CAUGHT then
			local u = span(T, wave, CAUGHT)
			local up = span(T, CAUGHT - 0.24, CAUGHT)
			me.Feet = w.Space * CF(1.6 * math.sin(T * 6) * (1 - u), HIGH * math.sin(math.pi / 2 * up), 36 + (STOP.Z - 36) * u) * ANG(0, math.pi, 0)
			me.Grounded = up <= 0
			me.Look = w.P(1, 5, 110)
			q.lamp, q.power, q.range, q.color = me.Root.Position + V(2, 3, 7), 0.9, 18, ICE
		elseif T >= CAUGHT and T < last then
			local fall = span(T, crash + 0.04, crash + 0.24)
			local ran = 1 - (1 - span(T, crash, RAN + 0.12)) ^ 1.8
			me.Feet = w.Space * CF(STOP + V(2.4 * ran, HIGH * (1 - fall * fall), 10 * ran)) * ANG(0, math.pi - 2.7 * smooth(span(T, RAN + 0.48, RAN + 0.85)), 0)
			me.Grounded = fall >= 1
			me.Look = if T < eyes then w.P(1, 5, 110) elseif T < SPLIT[1] + 0.1 then w.P(-2, 6.4, 100) elseif T < SPLIT[2] then w.P(-14, 7, 92) elseif T < SPLIT[3] then w.P(14, 7, 92) elseif T < crash then w.P(0, 2.4, 88) elseif T < RAN then w.P(1, 5, 112) elseif T < RAN + 0.45 then nil else w.P(0, 74, -20)
			q.lamp, q.power, q.range, q.color = if T < crash then w.Space * (STOP + V(3, 7, 9)) else me.Root.Position + V(-3, 5, 8), if T < crash then 0.75 else 1.2, 20, ICE
		elseif T >= last then
			me.Feet = w.Space * CF(0, 0, 90) * ANG(0, math.pi + 0.22, 0)
			me.Look = if T < last + 1.05 then w.P(3, 4.6, 106) else w.P(0.6, 11, 97)
			me.Extra = { Waist = V(0, 0.05 * math.sin(T * 41), 0.03 * math.sin(T * 53)), Neck = V(0, 0.07 * math.sin(T * 47), 0) }
			q.lamp, q.power, q.range, q.color = w.P(4, 7, 98), 0.55, 20, ICE
		end
	end
	function f.late(_, film)
		if film.T >= last then
			local head = me.Head
			cube.p[1].CFrame = head.CFrame * CF(0.1, head.Size.Y / 2 + 0.95, 0) * ANG(0, 0.5, 0)
		end
	end

	------------------------------------------------ the sounds, what flies about
	f.sound(0, "CueLegendary", { Land = crash })
	for i = 0, 4 do
		f.cue(0.17 + 0.34 * i, { Sfx = "Whack", Opts = { Volume = 0.25, Pitch = 1.5 }, Do = function()
			FX.Dust({ At = me.Feet.Position + V(0, 0.4, 0), N = 6, R = 0.7, Out = 3, S0 = 0.5, S1 = 2, Life = 0.7, Color = WHITE, Alpha = 0.4, Rise = 5 })
		end })
	end
	f.cue(K.ride + 1.3, { Sfx = "IceBreath" })
	f.sound(wave + 0.05, "WindHiss", { For = 1.3 })
	for i = 0, 5 do
		f.cue(wave + 0.08 + 0.2 * i, { Sfx = if i % 2 == 0 then "CrystalGrow" else "IceCrack", Opts = { Volume = 0.45 + 0.08 * i, Pitch = 0.9 + 0.05 * i }, Shake = { 0.3 + 0.1 * i, 0.2 }, Do = function()
			FX.Chunks({ At = w.P(0, 1, 20 + 11 * i), N = 9, R = 6, Dir = V(0, 1, 0.5), Spread = 0.6, Speed = 26, Size = { 0.3, 1 }, Life = 0.7, G = 60, Colors = { ICE, FROST } })
		end })
	end
	f.cue(CAUGHT, { Sfx = "IceBurst", Shake = { 1, 0.3 }, Do = function()
		FX.Dust({ At = w.Space * (STOP + V(0, 0.8, 3)), N = 9, R = 4, Out = 22, S0 = 1, S1 = 3.4, Life = 0.55, Color = FROST, Alpha = 0.5 })
	end })
	f.sound(white - 0.1, "Hush", { For = 0.5, To = 0.3 })
	f.sound(white + 0.2, "IceCrack", { Volume = 0.6, Pitch = 1.1 })
	f.sound(white + 0.62, "IceCrack", { Volume = 0.75, Pitch = 0.95 })
	f.sound(white + 1.1, "IceCrack", { Volume = 0.9, Pitch = 0.8 })
	for i, t in SPLIT do
		f.cue(t, { Sfx = "IceCrack", Opts = { Volume = 0.55 + 0.12 * i, Pitch = 1.35 + 0.1 * i }, Shake = { 0.15 * i, 0.12 } })
	end
	f.slow = { { At = crash + 0.05, Speed = 0.3, For = 0.4, In = 0.05, Out = 0.35 } }
	f.cue(crash, { Sfx = "GlassCrash", Shake = { 1.6, 0.6 }, Do = function()
		w.pulse = 1
		w.Flash(FROST, 0.22)
		local at = w.Space * (STOP + V(0, 5, 1))
		FX.Chunks({ At = at, N = 26, R = 3, Dir = V(0, 0.9, 0.6), Spread = 1.2, Speed = 46, Size = { 0.4, 1.9 }, Life = 1.2, G = 60, Colors = { ICE, FROST, DEEP }, Near = 6 })
		FX.Dust({ At = w.Space * (STOP + V(0, 1, 1)), N = 9, R = 4, Out = 28, S0 = 1.2, S1 = 4.4, Life = 0.6, Color = FROST, Alpha = 0.55 })
		for i = -2, 2 do -- the old wings come down in pieces
			FX.Chunks({ At = w.Space * (Kit.HUB + V(i * 44, 50 + 14 * math.abs(i), Kit.BACK + 10)), N = 12, R = 24, Dir = V(0.2 * i, 0.3, 0.8), Spread = 0.8, Speed = 50, Size = { 2.4, 8 }, Life = 1.7, G = 60, Colors = { ICE, FROST, rgb(255, 168, 110) } })
		end
	end })
	f.sound(crash + 0.01, "IceBurst")
	f.sound(crash + 0.02, "HitBoom", { Volume = 0.8 })
	f.sound(crash + 0.12, "WingCrystal")
	f.cue(RAN, { Sfx = "WhooshLow", Opts = { Volume = 0.4, Pitch = 1.4 }, Do = function()
		FX.Dust({ At = me.Feet.Position + V(0, 0.4, 0), N = 8, R = 0.8, Out = 7, S0 = 0.6, S1 = 2.2, Life = 0.6, Color = FROST, Alpha = 0.4 })
	end })
	f.sound(crash + 0.5, "ChoirHit", { Volume = 0.7 })
	f.sound(last + 0.25, "TeethChatter")
	for i = 0, 3 do
		f.act(last + 0.1 + 0.42 * i, function()
			FX.Dust({ At = me.Head.Position + w.Space:VectorToWorldSpace(V(0.75, -0.35, 0.8)), N = 3, R = 0.05, Out = 5, S0 = 0.15, S1 = 0.65, Life = 0.55, Color = WHITE, Alpha = 0.6, Dir = w.Space:VectorToWorldSpace(V(1, 0.15, 0.5)), Spread = 0.15 }) -- off to the side, or it would hide his face
		end)
	end
	f.sound(last + 1.05, "CrystalPing", { Volume = 0.6 })

	------------------------------------------------ the lens
	f.shot(0, { Cam = { V(-10, 3.9, 42.5), V(-8.8, 3.7, 35.5) }, Look = { V(0, 4, 46.5), V(0, 4.1, 38.5) }, Mm = { 27, 30 }, Hand = 0.3, Ease = "Linear", Grade = { Tint = f.W0.Tint, Contrast = 0.12, Saturation = 0.1, In = 0.2 } })
	f.shot(wave, { Cam = { V(1.6, 1.4, 104), V(1, 1.8, 96) }, Look = { V(0, 7, 40), V(0, 6, 78) }, Mm = { 54, 27 }, Hand = 0.5, Ease = "Linear", Grade = { Tint = rgb(214, 234, 255), Contrast = 0.1, Saturation = -0.4, In = 1.3 } })
	f.shot(white, { Cam = { V(34, 88, 236), V(28, 84, 226) }, Look = { V(0, 50, 0), V(0, 62, -10) }, Mm = { 19, 19 }, Hand = 0.1, Ease = "Linear", Grade = { Tint = rgb(208, 232, 255), Contrast = 0.12, Saturation = -0.55, Brightness = 0.07, In = 0 } })
	f.shot(eyes, { Cam = { STOP + V(-1.6, 6, 11.5), STOP + V(-0.7, 6.2, 9.4) }, Look = { STOP + V(0, 6.2, 0), STOP + V(0, 6.4, 0) }, Mm = { 32, 36 }, Hand = 0.12, Ease = "InOut", Grade = { Tint = rgb(214, 234, 255), Contrast = 0.12, Saturation = -0.4, In = 0 } })
	f.shot(crash, { Cam = { STOP + V(-2.6, 1.8, 15), STOP + V(-4.4, 1.9, 23) }, Look = { STOP + V(0, 5, 0), V(0, 43, 0) }, Mm = { 20, 15 }, Hand = 0.5, Ease = "InOut", Grade = { Tint = f.W1.Tint, Contrast = 0.12, Saturation = 0.12, In = 0.1 } })
	f.shot(last, { Cam = { V(2, 5, 97.6), V(3, 3.4, 101.6) }, Look = { V(0, 5, 90), V(-0.6, 10, 88) }, Mm = { 30, 16 }, Hand = 0.2, Ease = "InOut" })
end

------------------------------------------------------------------------------------------------------------ 7: into the heart and out again

-- It floats off his palm by itself, he snatches at nothing, and it goes round the heart like a moon; then the boughs turn past the lens
OPEN[7] = function(f)
	local w, S, me, FX, K, B, M = f.w, f.S, f.me, f.FX, f.K, f.B, f.M
	local float, loose, home = 1.8, 2, 2.6
	K.sink, K.hush, K.beat = home, home + 0.02, 2.74
	f.pose(K.press, "treeLoft", nil, true)
	f.pose(1.88, "treeGrasp", 0.1)
	f.pose(2.06, "treeTurnA", 0.12)
	f.pose(2.24, "treeTurnB", 0.14)
	f.pose(2.42, "treeTurnA", 0.14)
	f.pose(2.6, "treeKnot", 0.14)
	local AT, FRONT = V(1.6, 4, 16), -2.45
	local INTO = V(0.4, 17, 9.2)
	local function orbit(T) -- round the heart's foot: off to the right, behind it, over his head from the left, and in
		local u = span(T, loose, home)
		local a, r = 4.9 + 1.98 * math.pi * (0.3 * u + 0.7 * smooth(u)), 1 - 0.36 * smooth(span(u, 0.72, 1))
		return V(16 * r * math.cos(a), 10.4 + 6.6 * u + 1.8 * math.sin(2 * a), -14 * r * math.sin(a))
	end
	local side = if B.End.X > 20 then -1 else 1
	local trail = f.prop(10, { Shape = Enum.PartType.Ball, Material = Enum.Material.Neon }) -- little moons of its own
	for i, p in trail.p do
		p.Size, p.Color = Vector3.one * (1.3 - 0.09 * i), f.full:Lerp(rgb(200, 150, 255), 0.08 * i)
	end
	local function lens(T) -- from the middle of what it sees: it goes round from one side to the other, and comes down
		local u = smooth(span(T, K.ride - 0.1, K.gong))
		local a, r = side * math.rad(66 - 74 * u), 40 + 10 * u
		return V(r * math.sin(a), 22 - 16 * u, r * math.cos(a))
	end
	local function helix(T) -- it winds round the bough as the lens does, always on its near side; and in the end round the medal
		local u = f.ride(T)
		local p, t = B.At(math.min(u * 1.05, 1))
		local n = t:Cross(lens(T)).Unit
		local a = 1.1 * math.sin(11 * (T - K.ride))
		p += (n * math.sin(a) + n:Cross(t).Unit * math.cos(a)) * 11
		local b = 6.4 * (T - 3.5)
		return p:Lerp(M + V(19 * math.sin(b), 5 * math.cos(b), 6 + 15 * math.cos(b)), smooth(span(u, 0.72, 1)))
	end
	local function shade(k) -- the great wings behind it: their white would swallow a light
		for _, g in S.wings.guis do
			g.Brightness = 1.15 * k
		end
	end
	function f.left()
		shade(1)
	end
	function f.give(T, q)
		if T < K.ride then
			local p, before = nil, nil
			if T < loose then
				local u = smooth(span(T, float, loose))
				if T < float then
					local hand = me.Model:FindFirstChild("LeftHand") or me.Hand
					f.held = w.Space:PointToObjectSpace(hand.Position) + V(0, 1.1, 0)
				end
				p = (f.held or AT + V(2, 5, 1)):Lerp(orbit(loose), u * u) + V(0, 2.6 * math.sin(math.pi * u), 0)
				before = p - V(0, 1, 0)
			else
				p, before = orbit(T), orbit(T - 0.02)
			end
			local a = (math.atan2(AT.X - p.X, AT.Z - p.Z) - FRONT + math.pi) % (2 * math.pi) - math.pi -- where it is, seen from him: + left
			f.yaw = (f.yaw or 0) + (0.36 * math.clamp(a, -1.5, 1.5) - (f.yaw or 0)) * (1 - math.exp(-14 * f.dt)) -- he twists after it, and at his back round to the other side
			me.Feet = w.Space * CF(AT + V(0, 0.9 * math.sin(math.pi * span(T, 1.88, 2.1)), 0)) * ANG(0, FRONT + f.yaw, 0)
			me.Grounded = T < 1.88 or T > 2.1
			me.Look = w.Space * p
			hold(f, if T < home + 0.06 then CF(p) * ANG(0, 5 * T, 0.3) else nil, HELD * (1 + 0.7 * smooth(span(T, loose, loose + 0.2))))
			f.burn(q, if T < home then p + V(0, 0, 1) else INTO + V(0, 1, 7), nil, if T < home then 1 else 1.4)
			if T > loose and T < home then
				f.spit(p, (p - before).Unit)
			end
			q.range = 26
			for i = 1, trail.n do
				local t = T - 0.03 * i
				trail.cf[i] = if t > loose and t < home then w.Space * CF(orbit(t)) else AWAY
			end
			return
		end
		if not f.grown then
			f.grown = true
			shade(0.5)
			for _, p in trail.p do
				p.Size *= 1.4
			end
		end
		hold(f)
		me.Feet, me.Look = w.Space * CF(AT) * ANG(0, 0.3, 0), w.Space * V(0, 40, 0)
		local u = f.ride(T)
		Kit.thread(B, u * B.Long)
		local p = helix(T)
		f.burn(q, p, if T < K.gong then p - helix(T - 0.02) else nil, 1.3)
		for i = 1, trail.n do
			trail.cf[i] = w.Space * CF(helix(math.max(T - 0.035 * i, K.ride)))
		end
	end
	f.shot(K.press, { Cam = { V(12, 6.4, 25), V(13, 5.8, 27) }, Look = { V(2.4, 9.2, 14), V(0.6, 12.4, 6) }, Mm = { 24, 21 }, Hand = 0.35, Roll = { 6, -4 }, Ease = "InOut", Grade = { Tint = f.W0.Tint, Contrast = 0.12, Saturation = 0.05, In = 0.2 } })
	local function middle(T)
		return B.At(math.min(f.ride(T) * 1.05, 1)):Lerp(M, smooth(span(T, 3.3, 3.72)))
	end
	f.shot(K.ride, { Cam = if w.Calm then M + V(side * -6, 5, 50) else function()
		return w.Space * (middle(w.Film.T) + lens(w.Film.T))
	end, Look = if w.Calm then M else function()
		return w.Space * middle(w.Film.T)
	end, Mm = { 22, 26 }, Roll = { 18 * side, -8 * side }, Hand = 0.3, Ease = "Linear" })

	f.sound(K.press, "GlideShimmer", { Volume = 0.7, Pitch = 1.1 })
	f.sound(1.86, "ClothRush", { Volume = 0.4 })
	f.sound(loose, "Whirl", { Volume = 0.7 })
	f.sound(2.2, "WhooshBy", { Volume = 0.7, Land = 0.14 })
	f.into(INTO, { Shake = { 0.6, 0.35 } })
	f.sound(K.ride, "StarLine", { Volume = 0.6 })
	f.sound(K.ride + 0.1, "WhooshLow", { Volume = 0.5 })
end

LOOK[7] = function(f)
	local w, S, me, FX, K = f.w, f.S, f.me, f.FX, f.K
	local RIM, PALE, DEEP = rgb(190, 92, 255), rgb(240, 214, 255), rgb(58, 34, 128)
	local draw, held, out, last = 4.15, 6.95, 8.65, 11.05
	local SHUT, POKE = 6.6, 8.25
	f.last = last
	f.second()
	local AT = V(0, 4, 10.4)
	local BALL = AT + V(0, 3.25, -2) -- between his hands

	------------------------------------------------ him
	f.steps(0, K.press, 0.44, "treeSkateL", "treeSkateR")
	function f.come(T)
		local u = 1 - T / K.press
		me.Feet = w.Space * CF(2.4 * math.cos(T * 7.1) * (0.4 + 0.6 * u), 0, 34 + 42 * u ^ 1.35) * ANG(0, 0.2 * math.sin(T * 7.1), 0)
		me.Look = if T > 0.5 and T < 1.25 then me.Root.Position + w.Space:VectorToWorldSpace(V(-7, 1.6, -5)) else w.P(0, 9, 10)
	end
	f.pose(f.part, "treeCling", nil, true)
	f.pose(SHUT - 0.15, "treeBall", 0.3)
	f.pose(held, "treeBall", nil, true)
	f.pose(POKE - 0.35, "treePoke", 0.28)
	f.pose(out, "treeHurled", 0.05)
	f.pose(out + 0.62, "treeBump", 0.12)
	f.steps(last, last + f.tail, 0.52, "treeDizzyA", "treeDizzyB")

	------------------------------------------------ what goes in and comes out, and what is left in between
	local boughs = {}
	for key, e in S.bough do
		e.medal:PivotTo(w.Space * CF(e.End))
		table.insert(boughs, { e = e, rope = Kit.body(w, e.rope, CF(Kit.HUB)), medal = Kit.body(w, e.medal, CF(Kit.HUB)), far = e.End.Magnitude })
	end
	table.sort(boughs, function(a, b)
		return a.far < b.far
	end)
	local hole = f.pool(1, { Shape = Enum.PartType.Ball, Color = rgb(10, 4, 22) })
	local rim, RIMS = f.pool(3, { Shape = Enum.PartType.Cylinder, Material = Enum.Material.Neon }), { { 1.4, PALE, 0.15 }, { 1.8, RIM, 0.35 }, { 2.2, rgb(255, 120, 214), 0.7 } } -- the discs round it, how far across, how clear
	for i, p in rim.p do
		p.Color, p.Transparency = RIMS[i][2], RIMS[i][3]
	end
	local LIES = ANG(0.06, 0, 0.32) -- aslant to the lens
	local dust, rng = f.pool(12, { Material = Enum.Material.Neon, Color = PALE }), Random.new(5)
	for i, p in dust.p do
		p.Size = Vector3.one * rng:NextNumber(0.07, 0.16)
		p.Color = RIM:Lerp(PALE, rng:NextNumber())
	end
	local stars = f.pool(10, { Material = Enum.Material.Neon, Color = rgb(255, 214, 96), Size = V(0.42, 0.42, 0.16) })

	------------------------------------------------ the frame
	f.sky(draw, f.old, dimmed(f.old, 0.7, DEEP), 1.6)
	f.sky(SHUT - 0.3, f.old, dimmed(f.old, 0.34, DEEP), 0.7)
	f.sky(out, f.new, nil, 0.03)
	function f.play(T, q)
		q.own = T < K.gong
		q.back = if T < K.gong then q.back elseif T < out then 10 + 40 * smooth(span(T, draw, SHUT)) else 9 + 2 * math.sin(T * 1.6)
		q.first, q.second = T < SHUT, T >= out
		q.tone = span(T, out, out + 0.3)

		if T >= draw and T < out then
			local e = smooth(span(T, draw + 0.9, SHUT)) -- its middle comes down into his arms
			local c = Kit.HUB:Lerp(BALL, e)
			local u = span(T, draw + 0.15, SHUT - 0.1)
			q.k = 1.12 * (1 - u ^ 1.7) + 0.01
			q.at = (Kit.HUB + V(0, 0, Kit.BACK)):Lerp(c + V(0, 0, -3), u ^ 1.5)
			q.spin = -4.6 * u ^ 2.2
			q.size = math.max(q.size * (1 - 0.975 * smooth(span(T, draw + 1.1, SHUT))), 0.02)
			q.heart = c - Kit.HUB
			q.glow = 1 - 0.8 * e
			for i, b in boughs do
				local t = draw + 0.2 + 0.16 * i
				local x = span(T, t, t + 1.35) ^ 1.8
				local cf = if x < 1 then CF(c) * ANG(0, 0, -4 * x) else CF(0, -3000, 0)
				b.rope.Set(cf, math.max(1 - x, 0.02))
				b.medal.Set(cf, math.max(1 - x, 0.02))
			end
			if T >= SHUT then
				q.heart = V(0, -3000, 0)
			end
			f.apart = true
		elseif T >= out then
			local u = span(T, out, out + 1.15)
			local x = Kit.thrown(u)
			q.k = (if T < last then 1 else 0.85) * math.max(x, 0.02)
			q.at = (BALL + V(0, 0, -3)):Lerp(Kit.HUB + V(0, 0, Kit.BACK), smooth(span(T, out, out + 0.5)))
			q.spin = 5.4 * (1 - smooth(span(T, out, out + 1.7))) ^ 1.6
			local y = Kit.thrown(span(T, out + 0.05, out + 0.7))
			q.size = math.max(q.size * y, 0.02)
			q.heart += (BALL - Kit.HUB) * (1 - smooth(span(T, out, out + 0.45)))
			for _, g in S.next.guis do
				g.Brightness = 1.15 + 0.7 * Kit.dying(T, out + 0.1, 1.5)
			end
			if f.apart ~= false then
				local all = T >= out + 1.75
				for i, b in boughs do
					local v = span(T, out + 0.08 * i, out + 0.08 * i + 1)
					local k = if all then 1 else math.max(Kit.thrown(v), 0.02)
					local cf = CF(Kit.HUB) * ANG(0, 0, if all then 0 else 3.4 * (1 - smooth(v)))
					b.rope.Set(cf, k)
					b.medal.Set(cf, k)
				end
				f.apart = not all
			end
		end
		-- the point it has all gone into
		local on = T >= SHUT - 0.25 and T < out
		hole.live = T >= SHUT - 0.3 and T < out + 0.1
		rim.live, dust.live = hole.live, hole.live
		if hole.live then
			local k = Kit.thrown(span(T, SHUT - 0.25, SHUT + 0.1)) * (1 + 0.05 * math.sin(T * 5))
			local poke = Kit.dying(T, POKE, 6) * math.sin((T - POKE) * 30) * 0.18
			k *= 1 + poke + 0.5 * span(T, out - 0.16, out)
			hole.p[1].Size = Vector3.one * 0.95 * k
			local p = w.Space * BALL
			hole.cf[1] = if on then CF(p) else AWAY
			for i, d in RIMS do
				rim.p[i].Size = V(0.09 - 0.02 * i, d[1] * k, d[1] * k)
				rim.cf[i] = if on then CF(p) * LIES * ANG(0, 0, math.pi / 2) else AWAY
			end
			for i = 1, dust.n do
				local a = T * (5.2 - 0.2 * i) + i * 2.4
				local r = (0.85 + 0.12 * (i % 5)) * k
				dust.cf[i] = if on then CF(p) * LIES * CF(r * math.cos(a), 0.1 * math.sin(a * 2 + i), r * math.sin(a)) * ANG(a, i, 0) else AWAY
			end
		end
		-- the little stars he sees
		stars.live = T >= last - 0.05
		-- him
		if T >= K.gong and T < out then
			local pull = smooth(span(T, draw, draw + 0.5)) * (1 - smooth(span(T, SHUT - 0.5, SHUT - 0.1)))
			me.Feet = w.Space * CF(AT)
			me.Look = w.Space * BALL
			if T < SHUT then
				me.Extra = { Root = V(0.12 * pull * math.sin(T * 19), 0, 0.1 * pull * math.sin(T * 13)), Neck = V(0.1 * pull * math.sin(T * 23), 0, 0) }
			end
			if T >= held then
				me.Look = if T < held + 0.6 then w.Space * (BALL + V(0, 0.9, -2)) elseif T < held + 0.95 then w.P(-2.4, 8.7, 3) else w.Space * (BALL + V(0, 0.9, -2)) -- a little over it: his fringe would hide his eyes
			end
			q.lamp, q.power, q.range, q.color = w.Space * (BALL + (if T < SHUT then V(-1, 1.5, -2.6) else V(-0.5, 0.5, -2.2))), if T < SHUT then 1.1 else 1.7 + 0.25 * math.sin(T * 5), 16, RIM:Lerp(WHITE, 0.6)
		elseif T >= out and T < last then
			local v = span(T, out, out + 0.7)
			me.Feet = w.Space * CF(0, math.max(4 - 9 * v, 0) + 9 * math.sin(math.pi * v), AT.Z + 58 * (1 - (1 - v) ^ 1.6))
			me.Grounded = v >= 1
			me.Look = w.P(0, 16, 40)
			q.lamp, q.power, q.range, q.color = me.Root.Position + V(3, 6, 4), 1, 20, RIM
		elseif T >= last then
			me.Feet = w.Space * CF(0.3 * math.sin(T * 6), 0, 90) * ANG(0, math.pi - 0.16 + 0.14 * math.sin(T * 5), 0)
			me.Look = w.P(4 * math.sin(T * 5), 6 + 1.6 * math.cos(T * 5), 106)
			me.Extra = { Root = V(0, 0, 0.07 * math.sin(T * 6)) }
			q.lamp, q.power, q.range, q.color = w.P(-4, 8, 98), 1.1, 20, PALE
		end
	end
	function f.late(_, film)
		local T = film.T
		if stars.live then
			local head = me.Head.Position + V(0, 1.7, 0)
			for i = 1, 5 do
				local a = T * 5 + i * 2 * math.pi / 5
				local p = w.Space.Rotation * CF(1.75 * math.cos(a), 0.22 * math.sin(a * 2), 1.75 * math.sin(a)) + head
				stars.cf[2 * i - 1], stars.cf[2 * i] = p * ANG(0, 0, T * 2), p * ANG(0, 0, T * 2 + math.pi / 4)
			end
			workspace:BulkMoveTo(stars.p, stars.cf, Enum.BulkMoveMode.FireCFrameChanged)
		end
	end
	function f.clean() -- everything of the set back in its place
		for _, b in boughs do
			b.e.medal:PivotTo(w.Space * CF(b.e.End))
			b.rope.Set(CF(Kit.HUB), 1)
			b.medal.Set(CF(Kit.HUB), 1)
		end
		S.heart.Set(CF(Kit.HUB), 1)
	end

	------------------------------------------------ the sounds, what flies about
	f.sound(0, "CueMythic", { Land = out })
	for i = 0, 3 do
		f.cue(0.1 + 0.44 * i, { Sfx = "GlideShimmer", Opts = { Volume = 0.6, Pitch = 1 + 0.08 * (i % 2) }, Do = function()
			FX.Chunks({ At = me.Feet.Position + V(0, 0.4, 0), N = 7, R = 0.8, Dir = w.Space:VectorToWorldSpace(V(if i % 2 == 0 then -0.7 else 0.7, 0.7, -0.5)), Spread = 0.4, Speed = 13, Size = { 0.12, 0.4 }, Life = 0.6, G = 40, Colors = { rgb(214, 238, 255), WHITE } })
		end })
	end
	f.cue(draw, { Sfx = "RiserReverse", Opts = { Volume = 0.8 }, Shake = { 0.6, 2 } })
	f.sound(draw + 0.1, "TornadoLoop", { For = SHUT - draw - 0.2, To = 1 })
	f.sound(draw + 0.3, "Whirl", { Volume = 0.8 })
	for i = 0, 3 do -- blocks out of the ground and the air, into it
		f.act(draw + 0.1 + 0.4 * i, function()
			local a = i * 2.2
			FX.Stream({ From = function()
				return w.P(80 * math.cos(a), 6 + 40 * (i % 3), 50 * math.sin(a) + 20)
			end, To = function()
				return w.Space * Kit.HUB:Lerp(BALL, smooth(span(w.Film.T, draw + 0.9, SHUT)))
			end, N = 9, Sec = 0.9, Over = 0.4, Arc = 24, R = 16, Size = { 1, 3.4 }, Colors = { rgb(176, 224, 255), rgb(232, 246, 255), RIM } })
		end)
	end
	f.cue(SHUT, { Sfx = "HitSub", Shake = { 0.8, 0.3 } })
	f.sound(SHUT + 0.02, "WhipPan", { Volume = 0.6, Pitch = 0.8 })
	f.sound(SHUT + 0.2, "Hush", { For = 1.4, To = 0.2 })
	f.sound(held + 0.1, "BedGlass", { Volume = 0.5, For = 1.2 })
	f.cue(POKE, { Sfx = "CrystalPing", Opts = { Volume = 0.9, Pitch = 1.3 }, Do = function()
		FX.Burst("TreePoke", function()
			return FXKit.layers(Kit.glints(10))
		end, w.Space * BALL, PALE, 1)
	end })
	f.cue(out, { Sfx = "HitBoom", Shake = { 1.8, 0.9 }, Do = function()
		w.pulse = 1
		w.Flash(PALE, 0.24)
		FX.Ring({ At = w.P(0, 5, 4), R0 = 6, R1 = 190, Sec = 0.9, H = 12, Color = RIM })
		FX.Chunks({ At = w.Space * (BALL + V(0, 2, -4)), N = 34, R = 2, Dir = V(0, 0.3, 0.7), Spread = 1.1, Speed = 120, Size = { 1, 4.6 }, Life = 1.5, G = 30, Colors = { RIM, PALE, DEEP } })
		FX.Burst("TreeNova", function()
			return FXKit.layers(R.embers(60, 170), R.twinkles(30), Kit.lines(12))
		end, w.Space * (BALL + V(0, 10, -4)), PALE, 1)
	end })
	f.sound(out + 0.02, "HitBraam", { Volume = 0.6 })
	f.sound(out + 0.05, "WhooshBig")
	f.sound(out + 0.25, "WingUnfurl")
	f.sound(out + 0.8, "ChoirHit", { Volume = 0.8 })
	f.cue(out + 0.7, { Sfx = "BodyThud", Shake = { 0.5, 0.25 }, Do = function()
		FX.Dust({ At = me.Feet.Position + V(0, 0.4, 0), N = 10, R = 1, Out = 16, S0 = 1, S1 = 4, Life = 0.7, Color = PALE, Alpha = 0.4 })
	end })
	for i = 0, 7 do
		f.sound(last + 0.05 + 0.25 * i, "StarPing", { Volume = 0.35, Pitch = 1.1 + 0.12 * (i % 5) })
	end

	------------------------------------------------ the lens
	f.shot(0, { Cam = if w.Calm then { V(-8, 2, 58) } else function()
		return me.Root.Position + w.Space:VectorToWorldSpace(V(-6.6, -1.4, -5.4 + 1.1 * w.Film.T))
	end, Look = if w.Calm then { V(0, 3.4, 52) } else function()
		return me.Root.Position + V(0, 0.7, 0)
	end, Mm = { 24, 27 }, Hand = 0.5, Roll = { 5, -3 }, Ease = "Linear", Grade = { Tint = f.W0.Tint, Contrast = 0.12, Saturation = 0.05, In = 0.2 } })
	f.shot(draw, { Cam = { V(-26, 66, 262), V(-20, 34, 116), V(-9, 11, 27) }, Look = { V(0, 56, 0), V(0, 26, 0), V(0, 8.6, 8) }, Mm = { 20, 28 }, Hand = 0.6, Ease = "InOut", Roll = { 0, 22 }, Grade = { Tint = rgb(236, 224, 255), Contrast = 0.14, Saturation = 0.08, In = 1 } })
	f.shot(held, { Cam = { AT + V(-2.7, 4.9, -7.6), AT + V(-1.7, 4.8, -6.2) }, Look = { AT + V(0, 4.35, 0), AT + V(0, 4.2, -0.6) }, Mm = { 30, 36 }, Hand = 0.12, Ease = "InOut", Grade = { Tint = rgb(236, 224, 255), Contrast = 0.14, Saturation = 0, In = 0.2 } })
	f.shot(out, { Cam = { V(3, 6, 62), V(5, 4, 114) }, Look = { V(0, 12, 0), V(0, 50, -30) }, Mm = { 18, 15 }, Hand = 0.6, Ease = "Out", Roll = { -46, 0 }, Grade = { Tint = f.W1.Tint, Contrast = 0.14, Saturation = 0.12, In = 0.15 } })
	f.shot(last, { Cam = { V(-2, 5.4, 98), V(2.2, 4, 101.6), V(-1.4, 3, 104.4) }, Look = { V(0, 5.6, 90), V(0, 9, 89) }, Mm = { 28, 16 }, Hand = 0.4, Ease = "InOut", Roll = { -7, 7 } })
end

------------------------------------------------------------------------------------------------------------ 8: sunrise, and he with it

-- On one knee, his head bowed, he holds it up, and it goes by itself; then the medals of all five boughs light up in step, and one stays
OPEN[8] = function(f)
	local w, S, me, FX, K, B, M = f.w, f.S, f.me, f.FX, f.K, f.B, f.M
	local goes, AT = 2.14, V(0, 4, 15.6)
	K.sink, K.hush, K.beat = 2.52, 2.54, 2.72
	f.pose(K.press, "treeOffer", nil, true)
	f.pose(goes + 0.04, "treeOffered", 0.26)
	local ROW, all = { "Space", "Income", "Training", "Luck", "Bag" }, {}
	local sun = f.prop(10, { Shape = Enum.PartType.Cylinder, Material = Enum.Material.Neon })
	for i, key in ROW do
		all[i] = { e = S.bough[key], t = K.ride + 0.05 + 0.095 * i, mine = key == w.key }
		local c = S.bough[key].Colors
		sun.p[i].Color, sun.p[i].Transparency = c[2]:Lerp(c[1], 0.4), 0.2
		sun.p[i + 5].Color, sun.p[i + 5].Transparency = c[2]:Lerp(c[1], 0.4), 0.62
	end
	function f.left()
		for _, a in all do
			local e = a.e
			if not a.mine then
				Sets.Paint(e.face, e.Colors[2]:Lerp(e.Colors[3], 0.25))
				Sets.Paint(e.thread, e.Colors[2]:Lerp(BLACK, 0.25))
			end
		end
	end
	local close = 3.62 -- the four go out again, the lens goes to the one that stays
	function f.give(T, q)
		me.Feet, me.Look = w.Space * CF(AT), nil
		if T < K.ride then
			local l = me.Model:FindFirstChild("LeftHand")
			local palm = me.Hand.Position
			palm = w.Space:PointToObjectSpace(if l then (palm + l.Position) / 2 else palm) + V(0, 1.9, 0)
			if T < goes then
				f.held = palm
			end
			local u = span(T, goes, K.sink)
			local p = (f.held or palm):Lerp(V(0, 17, 9.4), u * u) + V(0, 0.05 * math.sin(T * 6), 0)
			hold(f, if T < K.sink + 0.05 then CF(p) * ANG(-0.35, math.pi + 0.3 + 5 * u, 0) else nil, HELD * 1.15)
			f.burn(q, p + V(0, 0.1, -0.7), nil, if T < K.sink then 1 else 1.4)
			if T > goes and T < K.sink then
				f.spit(p, V(0, 1, -0.3))
			end
			q.range = 15
			return
		end
		hold(f)
		Kit.thread(B, f.ride(T) * B.Long)
		f.burn(q, M + V(0, 6, 22), nil, 1.4 * smooth(span(T, 3.3, 3.6)))
		w.flame.Set(q.lamp, false)
		for i, a in all do
			local e = a.e
			local on = smooth(span(T, a.t, a.t + 0.07)) * (if a.mine then 1 else 1 - smooth(span(T, close - 0.06, close + 0.12)))
			local pop = on * (1 + 0.35 * Kit.dying(T, a.t, 7) * math.cos((T - a.t) * 20))
			Sets.Paint(e.face, e.Colors[2]:Lerp(e.Colors[3], 0.25):Lerp(e.Colors[1], 0.55 * on))
			if not a.mine then
				Sets.Paint(e.thread, e.Colors[2]:Lerp(BLACK, 0.25):Lerp(e.Colors[1], on))
			end
			for j, d in { 34, 52 } do
				local size = d * pop * (1 + 0.04 * math.sin(T * 9 + i))
				sun.p[i + 5 * j - 5].Size = V(0.5, math.max(size, 0.05), math.max(size, 0.05))
				sun.cf[i + 5 * j - 5] = if on > 0.03 then e.medal:GetPivot() * CF(0, -20, -3.4 - j) * ANG(0, math.pi / 2, 0) else AWAY
			end
		end
	end
	f.shot(K.press, { Cam = { V(-3.8, 5.3, 4.4), V(-2.6, 4.8, 5) }, Look = { V(0.1, 8.1, 15.6), V(0.3, 9, 14) }, Mm = { 25, 29 }, Hand = 0.15, Ease = "InOut", Grade = { Tint = f.W0.Tint, Contrast = 0.12, Saturation = 0.05, In = 0.2 } })
	-- (not higher: a disc of light farther off than the middle of the wings' pictures would be drawn under them)
	local high, side = V(0, 152, 256), if M.X > 20 then -1 else 1
	f.shot(K.ride, { Cam = if w.Calm then M + V(side * 10, 24, 54) else function()
		return w.Space * high:Lerp(M + V(side * 10, 24, 54), smooth(span(w.Film.T, close - 0.12, K.gong + 0.1)))
	end, Look = if w.Calm then M else function()
		return w.Space * V(6, 84, 0):Lerp(M, smooth(span(w.Film.T, close - 0.16, K.gong)))
	end, Mm = { 29, 25 }, Hand = 0.15, Ease = "Linear" })

	f.sound(K.press, "ChoirSwell", { Volume = 0.4 })
	f.sound(goes, "GlideShimmer", { Volume = 0.6 })
	f.into(V(0, 17, 9.4))
	for i, a in all do
		f.cue(a.t, { Sfx = "CeremonyDrum", Opts = { Volume = 0.8, Pitch = 0.9 + 0.05 * i }, Shake = { 0.25, 0.12 } })
		f.sound(a.t, "HarpNote", { Volume = 0.7, Pitch = ({ 0.75, 0.841, 1, 1.122, 1.26 })[i] })
	end
	f.sound(close - 0.1, "WhooshBig", { Volume = 0.6, Land = 0.3 })
end

LOOK[8] = function(f)
	local w, S, me, FX, K = f.w, f.S, f.me, f.FX, f.K
	local SUN, MARBLE, DUSK = rgb(255, 222, 140), rgb(250, 242, 226), rgb(74, 46, 116)
	local climbs, rise, last = 4.15, 8.05, 11.05
	local DRUM, DAWN = { 4.6, 5.35, 6.1, 6.85 }, 7.4
	f.last = last
	local old, new = feathers(S.wings, f.old), feathers(f.second(), f.new)
	local function beat(e) -- the drum beat at which the light reaches it
		return DRUM[if e.bone then 1 else math.clamp(1 + math.ceil(e.out * 3), 2, 4)]
	end
	for _, e in new do
		(if e.bone then climb else wipe)(f, e)
		e.t = beat(e)
	end
	local halo = nil
	for l in S.next.labels do
		halo = if l.Name:find("Halo") then l else halo
	end
	for _, e in old do
		e.t = beat(e)
	end
	-- the halo of the great wings, and where he has to be for it to stand round his head
	local size = w.wide / Wings.Reach(Wings.LOOKS[f.new])
	local TOP = V(-12, Kit.HUB.Y + 11.6 * size * 0.9 - 60.6, 60)

	------------------------------------------------ him
	f.steps(0, K.press, 0.56, "treeBearA", "treeBearB")
	function f.come(T)
		me.Feet = w.Space * CF(0, 0, 49 - 6.4 * T)
		me.Look = if T > 0.6 and T < 1.35 then w.P(-10, 16, 22) else w.P(0, 5, 26)
	end
	f.pose(f.part, "treeMarvel", nil, true)
	f.pose(rise, "treeTeeterA", nil, true)
	f.pose(rise + 0.32, "treeTeeterB", 0.26)
	f.pose(rise + 0.68, "treeTeeterA", 0.24)
	f.pose(rise + 1.05, "treeFold", 0.3)
	f.pose(last, "treeFold", nil, true)
	f.pose(last + 0.6, "treeRing", 0.25)
	f.pose(last + 1.2, "treeWho", 0.24)

	------------------------------------------------ the gate behind the wings, the column of light
	local GATE, W, H = -100, 88, 330
	local gate, LEAF = f.pool(30, { Color = MARBLE }), { -- x from the hinge, y, z; size; gold
		{ V(W / 2, H / 2 - 40, 0), V(W, H, 6) }, { V(4, H / 2 - 40, 3.4), V(8, H, 4), true }, { V(W - 4, H / 2 - 40, 3.4), V(8, H, 4), true },
		{ V(W / 2, -36, 3.4), V(W - 16, 8, 4), true }, { V(W / 2, 72, 3.4), V(W - 16, 8, 4), true }, { V(W / 2, 180, 3.4), V(W - 16, 8, 4), true }, { V(W / 2, H - 44, 3.4), V(W - 16, 8, 4), true },
		{ V(W / 2, 18, 3), V(W - 34, 78, 4) }, { V(W / 2, 126, 3), V(W - 34, 78, 4) }, { V(W / 2, 233, 3), V(W - 34, 76, 4) }, { V(W - 15, 104, 7), V(6, 30, 7), true },
	}
	local FRAME = { { V(-W - 12, H / 2 - 40, 0), V(24, H, 24) }, { V(W + 12, H / 2 - 40, 0), V(24, H, 24) }, { V(0, H - 28, 0), V(2 * W + 74, 24, 28), true }, { V(0, H - 6, 0), V(2 * W + 30, 20, 22) }, { V(0, H + 13, 0), V(2 * W - 40, 18, 22) }, { V(0, H + 30, 0), V(2 * W - 110, 16, 22), true } }
	for i, p in gate.p do
		local b = if i <= 22 then LEAF[(i - 1) % 11 + 1] else FRAME[i - 22]
		if b then
			p.Size, p.Color = b[2], if b[3] then GOLD else MARBLE
		else -- the light in the slit
			p.Material, p.Color = Enum.Material.Neon, SUN
		end
	end
	local beam = f.pool(3, { Shape = Enum.PartType.Cylinder, Material = Enum.Material.Neon, Color = SUN })
	beam.p[1].Transparency, beam.p[2].Transparency, beam.p[2].Color = 0.62, 0.25, WHITE:Lerp(SUN, 0.3)
	beam.p[3].Material, beam.p[3].Color, beam.p[3].Size = Enum.Material.SmoothPlastic, GOLD, V(0.8, 7.6, 7.6)
	local coil, rng = f.pool(20, { Color = GOLD }), Random.new(2)
	for i, p in coil.p do
		p.Size, p.Color = Vector3.one * rng:NextNumber(0.5, 1.5), if i % 3 == 0 then WHITE:Lerp(SUN, 0.4) else GOLD
	end

	------------------------------------------------ the frame
	f.sky(climbs, f.old, dimmed(f.old, 0.58, DUSK), 0.3)
	for i, t in DRUM do
		f.sky(t, f.old, dimmed(f.old, 0.56 + 0.1 * i, DUSK:Lerp(SUN, 0.13 * i)), 0.5)
	end
	f.sky(DAWN, f.new, dimmed(f.new, 0.85), 0.05)
	f.sky(DAWN + 0.15, f.new, nil, 1)
	local function height(T)
		return if w.Calm then TOP.Y else 0.8 + (TOP.Y - 0.8) * smooth(span(T, rise + 0.1, last - 0.05))
	end
	function f.play(T, q)
		q.own = T < K.gong
		q.back = if T < K.gong then q.back else 9 + 2 * math.sin(T * 1.6)
		q.k = if T < climbs then q.k elseif T < rise then 1.05 else 0.9
		q.second, q.first = T >= climbs, T < DRUM[4] + 0.7
		q.tone = smooth(span(T, DAWN, DAWN + 0.5))
		if T >= climbs then
			for _, e in new do
				local u = span(T, e.t, e.t + (if e.bone then 0.55 else 0.45) + 0.12 * (e.out * 3 % 1))
				e.Set(if e.bone then u else smooth(u))
			end
			local hit = 0
			for _, t in DRUM do
				hit += Kit.dying(T, t, 2.6)
			end
			hit = math.min(hit, 1) + Kit.dying(T, DAWN, 1.4)
			for _, g in S.next.guis do
				g.Brightness = 1.15 + 0.5 * hit
			end
			if halo then
				halo.ImageTransparency = 1 - smooth(span(T, DAWN + 0.1, DAWN + 0.5))
			end

		end
		if T >= climbs and q.first then
			for _, e in old do
				e.l.ImageTransparency = smooth(span(T, e.t + 0.05, e.t + 0.5))
			end
			for _, g in S.wings.guis do
				g.Brightness = 0.7
			end
		end
		-- the gate
		gate.live = T >= climbs and T < last + 0.05
		if gate.live then
			local a = 1.8 * smooth(span(T, DAWN - 0.35, DAWN + 1.1))
			for i = 1, 22 do
				local side, b = if i <= 11 then -1 else 1, LEAF[(i - 1) % 11 + 1]
				gate.cf[i] = w.Space * CF(side * W, 0, GATE) * ANG(0, -side * a, 0) * CF(-side * b[1].X, b[1].Y, b[1].Z)
			end
			for i, b in FRAME do
				gate.cf[22 + i] = w.Space * CF(b[1] + V(0, 0, GATE))
			end
			local slit = 1.2 + 0.7 * #DRUM * span(T, DRUM[1], DAWN)
			if slit ~= f.slit then
				f.slit = slit
				gate.p[29].Size, gate.p[30].Size = V(slit, H - 8, 7), V(slit * 0.5, H - 8, 9)
			end
			gate.cf[29] = if T < DAWN then w.Space * CF(0, H / 2 - 40, GATE + 0.5) else AWAY
			gate.cf[30] = if T < DAWN then w.Space * CF(0, H / 2 - 40, GATE + 0.5) else AWAY
		end
		-- the column
		local y = height(T)
		beam.live, coil.live = T >= rise - 0.05, T >= rise - 0.05
		if beam.live then
			local up = y + 26
			for i, d in { 6.4, 3 } do
				beam.p[i].Size = V(up, d, d)
				beam.cf[i] = w.Space * CF(TOP.X, up / 2 - 26, TOP.Z) * ANG(0, 0, math.pi / 2)
			end
			beam.cf[3] = w.Space * CF(TOP.X, y - 0.4, TOP.Z) * ANG(0, 0, math.pi / 2)
			for i = 1, coil.n do
				local h = (i * 2.3 + T * 9) % 40 - 41 -- up to his feet, never before him
				local r = 4.6 + 1.1 * (i % 3)
				coil.cf[i] = w.Space * CF(TOP.X + r * math.cos(i * 2.4 + T * 2.6), y + h, TOP.Z + r * math.sin(i * 2.4 + T * 2.6)) * ANG(T + i, T * 1.3, i)
			end
		end
		-- him
		if T >= K.gong and T < rise then
			me.Feet = w.Space * CF(-2.5, 0, 52)
			me.Look = w.P(0, 90, -40)
			q.lamp, q.power, q.range, q.color = w.P(2, 9, 46), 1.1, 24, SUN
		elseif T >= rise then
			me.Feet = w.Space * CF(TOP.X, y, TOP.Z) * ANG(0, math.pi, 0)
			local x = TOP.X
			me.Look = if T < rise + 0.95 then w.P(x + 3, y - 5, TOP.Z + 7) elseif T < last - 0.75 then w.P(x - 14, y + 9, TOP.Z + 6) elseif T < last + 0.55 then w.P(x - 1, y + 4, TOP.Z + 14) elseif T < last + 1.2 then w.P(x + 1, y + 11, TOP.Z + 8) else w.P(x - 2, y + 3.4, TOP.Z + 14)
			q.lamp, q.power, q.range, q.color = w.P(x + 4, y + 7, TOP.Z + 8), 1, 20, SUN
		end
	end

	------------------------------------------------ the sounds, what flies about
	f.sound(0, "CueOlympus", { Land = DAWN })
	for i, t in DRUM do
		f.cue(t, { Sfx = "HitBoom", Opts = { Volume = 0.5 + 0.1 * i, Pitch = 0.78 }, Shake = { 0.35 + 0.15 * i, 0.3 }, Do = function()
			w.pulse = 0.8
			for side = -1, 1, 2 do
				FX.Burst("TreeDrum" .. side, function()
					return FXKit.layers(R.twinkles(20), R.embers(26, 60))
				end, w.Space * (Kit.HUB + V(side * (20 + 60 * i), 60 + 24 * i, Kit.BACK + 8)), SUN, 1)
			end
		end })
		f.sound(t + 0.04, "HarpNote", { Volume = 0.7, Pitch = 0.84 + 0.14 * i })
	end
	f.sound(DAWN - 0.4, "StoneTurn", { Volume = 0.8 })
	f.cue(DAWN - 0.3, { Sfx = "GateOpen", Shake = { 0.6, 1.2 } })
	f.cue(DAWN, { Sfx = "TrumpetCall", Shake = { 1, 0.5 }, Do = function()
		w.pulse = 1
		w.Flash(SUN, 0.2)
	end })
	f.sound(DAWN + 0.05, "BedOlympus")
	f.sound(DAWN + 0.1, "ChoirHit", { Volume = 0.8 })
	f.cue(rise + 0.1, { Sfx = "WhooshBig", Shake = { 0.7, 0.5 }, Do = function()
		FX.Ring({ At = w.P(TOP.X, 0.5, TOP.Z), R0 = 5, R1 = 60, Sec = 0.6, H = 5, Color = SUN })
	end })
	f.sound(rise + 0.12, "SparkleRise")
	f.sound(rise + 0.3, "ChoirSwell", { Volume = 0.8 })
	f.sound(last - 0.15, "WingUnfurl", { Volume = 0.6 })
	f.cue(last + 0.62, { Sfx = "RingChime", Do = function()
		FX.Burst("TreeRing", function()
			return FXKit.layers(Kit.glints(12))
		end, me.Hand.Position + V(0, 0.8, 0), SUN, 1)
	end })
	f.sound(last + 1.24, "HarpNote", { Volume = 0.6, Pitch = 1.5 })

	------------------------------------------------ the lens
	f.shot(0, { Cam = { V(-19, 21, 19), V(-15, 17, 16) }, Look = { V(0, 3.6, 46), V(0, 4.4, 39) }, Mm = { 46, 58 }, Hand = 0.15, Ease = "Linear", Grade = { Tint = f.W0.Tint, Contrast = 0.12, Saturation = 0.05, In = 0.2 } })
	f.shot(climbs, { Cam = { V(-9, 2.6, 72), V(-6, 60, 170), V(0, 118, 262) }, Look = { V(0, 27, 0), V(0, 90, -40), V(0, 122, -60) }, Mm = { 17, 17 }, Hand = 0.15, Ease = "InOut", Grade = { Tint = rgb(255, 240, 222), Contrast = 0.12, Saturation = 0.1, In = 0.5 } })
	local function near(e) -- beside him all the way up
		return V(7 - 9 * e, -1.6 + 1.2 * e, 14)
	end
	f.shot(rise, { Cam = if w.Calm then { TOP + near(0.5) } else function()
		local at = V(TOP.X, height(w.Film.T), TOP.Z) + near(span(w.Film.T, rise, last))
		return w.P(at.X, math.max(at.Y, 1.9), at.Z) -- never under the meadow
	end, Look = if w.Calm then { TOP + V(0, 4.8, 0) } else function()
		return w.P(TOP.X, height(w.Film.T) + 4.8, TOP.Z)
	end, Mm = { 18, 22 }, Hand = 0.4, Ease = "Linear", Grade = { Tint = f.W1.Tint, Contrast = 0.1, Saturation = 0.1, In = 0.2 } })
	f.shot(last, { Cam = { TOP + V(-0.9, 1.1, 9.5), TOP + V(-1.7, -1.5, 15) }, Look = { TOP + V(0.4, 4.7, 0), TOP + V(1.2, 6.6, 0) }, Mm = { 24, 19 }, Hand = 0.12, Ease = "InOut" })
end

------------------------------------------------------------------------------------------------------------ a group's first level

-- A road along the bought upgrade's bough: a frame a share u of the way up it and phi (radians) round it from the side the lens is on,
-- `high` studs over the bark, its top away from the wood. It looks up the bough, `back` down it. The gold rings round the wood are
-- jumped over. The leaves stand at 67 to 105 degrees on both sides: up to 60 the way is free
local SLIM = { Training = 0.0149, Luck = 0.0142, Bag = 0.0236 } -- how much thinner the wood gets a stud
local function road(f, u, phi, high, back)
	local p, t = f.B.At(u)
	local n = (Vector3.zAxis - t * t.Z).Unit
	local d = u * f.B.Long
	local r, ring = 6.05 - SLIM[f.w.key] * d, 0
	for _, at in { 34, 78, 126 } do
		ring = math.max(ring, smooth(1 - math.abs(d - at) / 9))
	end
	r += ring * (math.max(1.42 * r, if f.w.key == "Bag" then 0 else 7.9) - r)
	local up = n * math.cos(phi) + n:Cross(t) * math.sin(phi)
	return CFrame.lookAlong(p + up * (r + high), if back then -t else t, up)
end
-- the Roll of a shot that has `up` at the top of its picture
local function upright(cam, look, up)
	local d = (look - cam).Unit
	local right = d:Cross(Vector3.yAxis).Unit
	return math.deg(math.atan2(-up:Dot(right), up:Dot(right:Cross(d))))
end
-- it lies in the set at cf face up, its ring ahead
local function lay(f, cf, k)
	hold(f, cf and cf * ANG(-math.pi / 2, 0, 0), k)
end

LOOK.Wings = function(f)
	local w, S, me, FX, K, B = f.w, f.S, f.me, f.FX, f.K, f.B
	local short, light, full, cloud = w.Short, f.light, f.full, f.W0.Cloud
	local SIZE = 0.14 -- of the light: he stands on it
	local TOP = 5.55 * SIZE -- its face over its middle
	-- he jumps on, the heart knocks him up, seen from above, up over the medal, in the crown, the crown from before; short: from the trunk on
	local hop, kick, above, face, inside, wide, last = 1.65, 3.05, 3.95, 5.35, 6.06, 6.22, 7.85
	K.gong, K.open = 5.74, 6.3
	if short then
		hop, kick, above, face, inside, wide, last = -9, -8, 0, 1.02, 1.62, 1.76, 3.1
		K.gong, K.open = 1.34, 1.84
	end
	K.burst = K.open + 0.12
	K.light, K.press, K.hush, K.beat, K.sink, K.ride = hop, hop, kick - 0.5, kick, kick + 0.02, kick + 0.3
	f.last, f.tail = last, (if short then 4.08 else 10.28) - last
	f.settle = if short then 0.75 else 1.6 -- a skip lands behind his fall
	local burst = K.burst

	------------------------------------------------ the way of the light: up before the heart, along the trunk, over its medal, into the crown
	local START, CROWN = V(0, 1, 38.4), V(-4, 206, 6)
	local rise = Sets.Curve({ START, V(0, 1.3, 30), V(0, 6, 23.6), V(0, 18, 19.8), V(0, 36, 18.8), V(0, 50, 14.6), V(-0.6, 62, 5), V(-2, 73, -3.4) })
	local D1, D2 = 27, 90 -- studs up the trunk, from above
	local over = Sets.Curve({ road(f, D2 / B.Long, 0, 1).Position, V(14.6, 139, 9.4), V(5, 147, 7.6), V(-4, 153.5, 6.8), V(-9.4, 163, 7), V(-10, 175, 8), V(-7, 190, 8), CROWN })
	local function slalom(T) -- round the trunk to the left and to the right, between the leaves
		local x = span(T, above, face)
		return 0.7 * math.sin((if short then 1.9 else 2.6) * math.pi * x) * math.min(6 * (1 - x), 1)
	end
	local function out(T) -- the burst throws the lens back
		return 1 - (1 - span(T, burst, burst + (if short then 0.95 else 1.25))) ^ 2.4
	end
	local FAR = V(-12, 128, w.far + 6)
	local function lens(T)
		return V(-2, 209, 72):Lerp(FAR, out(T))
	end
	local NEAR = V(5.4, -3, -13.5) -- before the lens, in the end
	local HANG = FAR + NEAR
	local function board(T)
		if T < kick then -- it waits; his toe and his weight push it down, and it turns its ring to the heart
			local bob = 0.12 * math.sin(T * 3.4)
			for _, t in { { 0.72, 0.5 }, { hop + 0.42, 0.75 } } do
				bob -= t[2] * Kit.dying(T, t[1], 5) * math.cos((T - t[1]) * 15)
			end
			local tilt = 0.28 * Kit.dying(T, 0.72, 5) * math.cos((T - 0.72) * 15)
			local sway = 0.2 * math.sin((T - hop - 0.42) * 13) * Kit.dying(T, hop + 0.42, 2.6)
			return CF(START + V(0, bob, 0)) * ANG(0, math.pi * (1 - smooth(span(T, hop + 0.82, kick - 0.1))), 0) * ANG(tilt, 0, sway)
		elseif T < above then
			local p, way = rise(span(T, kick, above) ^ 1.45)
			return CFrame.lookAlong(p, way, Vector3.xAxis:Cross(way))
		elseif T < face then
			local phi, turn = slalom(T), (slalom(T + 0.02) - slalom(T - 0.02)) / 0.04 -- radians a second
			return road(f, (D1 + (D2 - D1) * span(T, above, face)) / B.Long, phi, 1) * ANG(0, 0.13 * turn, 0) * ANG(0, 0, 0.13 * turn)
		elseif T < burst then
			local u = if T < K.gong then 0.42 * span(T, face, K.gong) else 0.42 + 0.58 * span(T, K.gong, inside + 0.1)
			local p, way = over(u)
			return CFrame.lookAlong(p, way, (Vector3.zAxis - way * way.Z).Unit)
		end
		-- thrown out of the crown he comes down after the lens, in long turns
		local u = if w.Calm then 1 else out(T)
		local x = T - burst
		local p = (CROWN + V(0, 4, 14)):Lerp(lens(if w.Calm then last else T) + NEAR, smooth(u ^ 0.55)) + V(9 * math.sin(x * 4.6), 0, 0) * (1 - u)
		local hang = 0.25 * math.sin(T * 2.2)
		return CF(p + V(0, hang, 0)) * ANG(0, math.pi + 0.25 * math.cos(x * 4.6) * (1 - u), 0) * ANG(-0.3 * (1 - u), 0, 0.5 * math.cos(x * 4.6) * (1 - u) + 0.06 * math.sin(T * 1.7))
	end

	------------------------------------------------ the crown: block clouds round the end of the trunk
	local crown = { p = {}, cf = {}, at = {}, size = {} }
	for i = 1, 12 do
		local ring, n = if i <= 6 then -0.16 elseif i <= 11 then 0.5 else 1.4, if i <= 6 then 6 else 5
		local a = 2 * math.pi * i / n + ring
		local way = V(math.cos(ring) * math.sin(a), math.sin(ring), math.cos(ring) * math.cos(a))
		local p = w.Cloud("Puff1", CF(CROWN + way * 20) * ANG(0, i * 1.7, 0), 1.4 + 0.14 * (i % 3), WHITE:Lerp(light, 0.08 + 0.12 * (i % 3)))
		crown.p[i], crown.at[i], crown.size[i], crown.cf[i] = p, way, p.Size, p.CFrame
		table.insert(f.made, p)
	end

	------------------------------------------------ him
	f.pose(-1, "treeStoop", 0.01)
	f.pose(0.5, "treeToe", 0.2)
	f.pose(1.08, "treeStoop", 0.24)
	f.pose(hop, "treeStoop", nil, true)
	f.pose(hop + 0.1, "treeHopOn", 0.14)
	f.pose(hop + 0.4, "treeTeeterA", 0.12)
	f.pose(hop + 0.62, "treeTeeterB", 0.18)
	f.pose(hop + 0.84, "treeSurf", 0.2)
	f.pose(kick - 0.18, "treeCrouchUp", 0.14)
	f.pose(above, if short then "treeSurf" else "treeCrouchUp", nil, true)
	if not short then
		f.pose(above + 0.1, "treeCarveL", 0.16)
		f.pose(above + 0.42, "treeCarveR", 0.24)
		f.pose(above + 0.94, "treeCarveL", 0.24)
	else
		f.pose(above + 0.05, "treeCarveL", 0.16)
		f.pose(above + 0.5, "treeCarveR", 0.24)
	end
	f.pose(face - 0.12, "treeSurf", 0.14)
	f.pose(K.gong, "treeWhee", 0.1)
	f.pose(K.gong + 0.16, "treeCrouchUp", 0.12)
	f.pose(wide, "treeUpper", nil, true)
	f.pose(burst + 0.34, "treeCarveL", 0.26)
	f.pose(burst + 0.8, "treeWhee", 0.3)
	f.pose(last, "treeWhee", nil, true)
	local gone, looks, bye, drop, up = last + 0.28, last + 0.42, last + 0.76, last + 1.12, last + 1.42
	if not short and not w.Calm then
		f.pose(gone + 0.06, "treeProud", 0.14)
		f.pose(looks, "treeNaught", 0.16)
		f.pose(bye, "treeBye", 0.14)
		f.pose(drop, "treeDrop", 0.08)
		f.pose(up + 0.3, "treePhew", 0.16)
	end
	local function fall(T) -- how far he is under his place: he drops out of the picture, and the stroke of the great ones lifts him back
		if short or w.Calm or T < drop then
			return 0
		end
		local t = T - drop
		local low = -112 * math.min(t, up - drop) ^ 2
		return if T < up then low else low * (1 - Kit.thrown(span(T, up, up + 0.5)))
	end

	------------------------------------------------ the frame
	w.flame = FX.Fire(1, { Size = 3.4, Color = light:Lerp(full, 0.6), Wake = 0.8 })
	local FACES = ANG(0, -math.rad(30), 0) -- he stands a little across it, his left shoulder ahead
	local lit = false
	function f.play(T, q)
		local at = board(T)
		local on = short or w.Calm or T < gone
		q.back = if T < burst then q.back else 42 - 40 * Kit.thrown(span(T, burst, burst + 0.75)) + (q.back - 12) * span(T, burst + 0.7, burst + 1.3)
		q.meadow = if T > burst + 0.45 then 1 else 0
		q.lamp, q.power, q.range, q.color = w.Space * (at * V(0, 2.4, 0.5)), if T < kick then 0.5 else 1.1, if T < kick then 11 else 30, full:Lerp(WHITE, 0.3)
		if T > face - 0.15 and T <= K.gong then -- the light he rides falls on the crown before he is in it
			q.lamp, q.power, q.range, q.color = w.Space * (CROWN + (at.Position - CROWN).Unit * 44 + V(0, 0, 14)), 1.2, 60, light:Lerp(WHITE, 0.6)
		elseif T > K.gong and T < burst + 0.3 then -- and fills it from within
			q.power, q.range, q.color = 2.2, 46, light:Lerp(WHITE, 0.5)
		end
		lay(f, if on or T < last then at else nil, SIZE)
		local fast = T >= kick and T < last - 0.1
		if fast or lit then
			lit = fast
			w.flame.Set(w.Space * (at * V(0, -0.2, 2.6)), fast, (w.Space * at).LookVector)
		end
		if T >= above and T < K.gong then
			Kit.thread(B, D1 + (D2 - D1) * span(T, above, face) + 60 * span(T, face, K.gong))
		elseif T >= K.gong and f.rope ~= 1 then
			f.rope = 1
			Kit.thread(B, 999)
		end
		-- the crown: it swells round him, and flies apart
		crown.live = T >= inside - 0.1 and T < last
		if crown.live or T >= last and not f.bare then
			f.bare = T >= last
			local swell = 0.05 * Kit.dying(T, inside, 6) + 0.2 * smooth(span(T, burst - 0.2, burst - 0.02))
			local u = span(T, burst, burst + 0.95)
			local far = 20 * (1 + swell) + 170 * (1 - (1 - u) ^ 2.6)
			for i, p in crown.p do
				p.Size = crown.size[i] * ((1 + 0.6 * swell) * (1 - u) ^ 0.8 + 0.001)
				crown.cf[i] = if T >= last then AWAY else w.Space * (CF(CROWN + crown.at[i] * far - V(0, 40 * u * u, 0)) * ANG(u * (i % 3 - 1), i * 1.7 + u * 2, 0))
			end
			workspace:BulkMoveTo(crown.p, crown.cf, Enum.BulkMoveMode.FireCFrameChanged)
		end
		-- him
		q.own = T < last
		if T < hop then
			me.Feet = w.Space * CF(0.2, 0, 34.2) * ANG(0, math.pi, 0)
			me.Look = w.Space * at.Position
		elseif T < hop + 0.42 then
			local u = span(T, hop + 0.12, hop + 0.42)
			local p = V(0.2, 0, 34.2):Lerp(at.Position + V(0, TOP, 0), u)
			me.Feet, me.Grounded = w.Space * CF(p + V(0, 7 * u * (1 - u), 0)) * ANG(0, math.pi, 0), u <= 0
		elseif T < last then
			me.Feet = w.Space * at * CF(0, TOP, 0) * ANG(0, -math.rad(30) * smooth(span(T, hop + 0.6, kick - 0.1)), 0)
			me.Grounded = T < inside or T > burst + 0.3
			me.Look = if T < kick and T > hop + 0.8 then w.Space * V(-9, 3, 44) elseif T > burst + 0.7 then w.Space * (lens(T) + V(0, -0.6, 0)) else nil
		else
			local y = fall(T)
			local p = HANG + V(0, y + 0.25 * math.sin(T * 2.2), 0)
			if on then
				me.Feet = w.Space * at * CF(0, TOP, 0) * FACES
				me.Look = w.Space * (HANG + V(-1, 6, 30))
			else
				me.Feet, me.Grounded = w.Space * CF(p + V(0, TOP, 0)) * ANG(0, math.pi, 0), false
				me.Look = if T < bye then nil else w.Space * (HANG + V(-1.6, 4.4, 12))
			end
			q.at, q.k = HANG + V(0, 3.4 + 0.45 * y, -22), 50 / w.wide -- the great ones stand at his back as if they were his; they dive after him
			q.back += if short then 24 * math.sin(math.pi * span(T, last + 0.18, last + 0.86) ^ 0.7) else 34 * math.sin(math.pi * span(T, drop + 0.02, up + 0.4) ^ 0.7)
			q.lamp, q.power, q.range, q.color = w.Space * (HANG + V(3, 5, 8)), 0.9, 30, GOLD:Lerp(WHITE, 0.5)
		end
		me:Mode(if T < kick then "idle" elseif T < burst then "flare" else "hover")
		-- the picture's top is away from the trunk, where the lens looks along it
		local n = w.Film:Shot()
		local s = f.shots[n]
		if s.Up and not w.Calm then
			local cam, look = s.Cam(), s.Look()
			s.Roll = upright(cam, look, w.Space:VectorToWorldSpace(s.Up(T)))
		end
	end

	------------------------------------------------ the sounds, what flies about
	f.sound(0, "CueWonder", { Land = burst })
	if not short then
		f.sound(0.1, "CrystalRing", { Volume = 0.35 })
		f.cue(0.72, { Sfx = "CrystalPing", Opts = { Volume = 0.8 }, Do = function()
			FX.Burst("TreeToe", function()
				return FXKit.layers(Kit.glints(10))
			end, w.Space * (START + V(0, 0.4, -1.4)), light, 1)
		end })
		f.sound(1.1, "CrystalPing", { Volume = 0.4, Pitch = 1.33 })
		f.sound(hop + 0.1, "ClothRush", { Volume = 0.8 })
		f.cue(hop + 0.42, { Sfx = "HitMagic", Opts = { Volume = 0.5 }, Shake = { 0.4, 0.2 }, Do = function()
			FX.Dust({ At = w.Space * (START + V(0, -0.8, 0)), N = 12, R = 1.6, Out = 16, S0 = 0.8, S1 = 3, Life = 0.6, Color = light, Alpha = 0.45 })
			FX.Burst("TreeHopOn", function()
				return FXKit.layers(Kit.glints(14))
			end, w.Space * START, light, 1)
		end })
		f.sound(hop + 0.5, "WhooshFast", { Volume = 0.35 })
		f.sound(hop + 0.74, "WhooshFast", { Volume = 0.3, Pitch = 1.2 })
		f.sound(K.hush, "Hush", { For = kick - K.hush, To = 0.05 })
		f.sound(kick - 0.45, "BreathIn", { Volume = 0.7 })
		f.cue(kick, { Sfx = "HitBoom", Shake = { 1.4, 0.5 }, Do = function()
			w.pulse = 1.5
			w.Flash(light, 0.1)
			FX.Ring({ At = w.P(0, 0.5, 36), R0 = 3, R1 = 74, Sec = 0.7, H = 5, Color = light:Lerp(full, 0.4) })
			FX.Dust({ At = w.P(0, 0.6, 37), N = 16, R = 3, Out = 44, S0 = 1.4, S1 = 6, Life = 0.9, Color = WHITE:Lerp(light, 0.3), Alpha = 0.55 })
			FX.Chunks({ At = w.P(0, 0.8, 37), N = 22, R = 3, Dir = V(0, 0.8, 0.5), Spread = 0.8, Speed = 48, Size = { 0.3, 1.2 }, Life = 1, G = 62, Colors = { light, full, WHITE, rgb(104, 204, 84) } })
		end })
		f.sound(kick, "Heartbeat", { Volume = 1.4, Pitch = 0.5 })
		f.sound(kick + 0.02, "LaunchWhoosh")
		f.sound(kick + 0.1, "RiserShort", { Land = above - kick - 0.1 })
	end
	f.sound(above, "SurfRide", { For = K.gong - above, FadeOut = 0.3 })
	for i, x in if short then { 0.3, 0.72 } else { 0.24, 0.66, 1.12 } do -- his hand and the light's edge along the bark at every turn
		f.cue(above + x, { Sfx = "WhooshFast", Opts = { Volume = 0.5, Pitch = 0.9 + 0.12 * i }, Do = function()
			local cf = w.Space * board(above + x)
			FX.Chunks({ At = cf * V(if i % 2 == 1 then -2.4 else 2.4, -0.3, 0.6), N = 10, R = 0.8, Dir = cf.UpVector * 0.6 - cf.LookVector, Spread = 0.5, Speed = 30, Size = { 0.2, 0.7 }, Life = 0.6, G = 20, Colors = { light, GOLD, WHITE }, Near = 3 })
		end })
	end
	f.cue(K.gong, { Sfx = "BellToll", Opts = { Volume = 0.9, Pitch = 1.15 }, Shake = { 1, 0.35 }, Do = function()
		w.Flash(full, 0.08)
		FX.Burst("TreeGong", function()
			return FXKit.layers(R.embers(50, 90), R.twinkles(24))
		end, w.Space * (B.End + V(0, -20, 8)), light, 1)
	end })
	f.sound(K.gong, "HitMetal", { Volume = 0.6 })
	f.sound(K.gong + 0.02, "CrystalRing", { Volume = 0.5 })
	f.cue(inside, { Sfx = "CloudHit", Shake = { 0.6, 0.2 }, Do = function()
		FX.Puffs({ At = w.Space * (CROWN + V(0, -24, 2)), N = 3, R = 8, Out = 60, S0 = 0.1, S1 = 0.3, Life = 0.6, Color = WHITE:Lerp(light, 0.2), Flat = true })
	end })
	f.sound(burst - 0.26, "Hush", { For = 0.24, To = 0.1 })
	f.cue(burst, { Sfx = "CloudShatter", Shake = { 1.4, 0.8 }, Do = function()
		w.pulse = 1.2
		w.Flash(light:Lerp(WHITE, 0.6), 0.16)
		S.wings.burst = { t = 0, secs = 1, color = light }
		FX.Burst("TreeCrown", function()
			return FXKit.layers(R.twinkles(28), R.embers(40, 160), Kit.down())
		end, w.Space * CROWN, light, 1)
		FX.Chunks({ At = w.Space * (CROWN + V(0, 6, 10)), N = 34, R = 12, Dir = V(0, 0.4, 1), Spread = 0.9, Speed = 150, Size = { 1, 4 }, Life = 1.4, G = 40, Colors = { WHITE, light, WHITE:Lerp(light, 0.5) }, Near = 5 })
	end })
	f.sound(burst, "HitBoom", { Volume = 0.7 })
	f.sound(burst + 0.02, "WingUnfurl")
	f.sound(burst + 0.04, "ChoirHit", { Volume = 0.6 })
	f.sound(burst + 0.12, "WhooshBig", { Volume = 0.7 })
	f.act(burst + 0.2, function() -- the gust of the great ones, down on the cloud sea
		FX.Puffs({ At = w.P(0, -60, 0), N = if w.Calm then 3 else 5, R = 130, Out = 300, S0 = 0.5, S1 = 1.8, Life = 1.2, Color = cloud, Flat = true })
	end)
	if not short then
		f.sound(burst + 0.5, "GlideWind", { For = last - burst - 0.4, FadeOut = 0.5 })
	end
	if short or w.Calm then
		f.sound(last + 0.28, "WingFlapBig")
		f.sound(last + 0.3, "ChoirSwell", { Volume = 0.6 })
	else
		f.cue(gone, { Sfx = "SparkleRise", Opts = { Volume = 0.7 }, Do = function() -- the light goes up into the great wings
			local from = w.Space * HANG
			FX.Burst("TreeOff", function()
				return FXKit.layers(Kit.glints(18))
			end, from, light, 1)
			for side = -1, 1, 2 do
				FX.Stream({ From = function()
					return from + V(side, 0.4, 0)
				end, To = function()
					return w.Space * (HANG + V(side * 15, 12, -21))
				end, N = 12, Sec = 0.34, Over = 0.2, Arc = 3, Size = { 0.3, 0.7 }, Colors = { light, full }, Glow = true })
			end
		end })
		f.sound(looks, "Hush", { For = drop - looks, To = 0.15 })
		f.sound(bye, "BreathIn", { Volume = 0.6 })
		f.sound(drop, "WhooshLow", { Volume = 0.9 })
		f.cue(up - 0.12, { Sfx = "WingFlapBig", Shake = { 0.4, 0.3 }, Do = function()
			FX.Dust({ At = w.Space * (HANG + V(0, -5, -2)), N = 16, R = 3, Out = 12, S0 = 1.4, S1 = 5, Life = 0.8, Color = cloud, Alpha = 0.5, Rise = 14 })
		end })
		f.sound(up + 0.05, "ChoirSwell", { Volume = 0.6 })
	end

	------------------------------------------------ the lens
	local warm = { Tint = f.W0.Tint, Contrast = 0.12, Saturation = 0.12, In = 0.2 }
	local function him()
		return w.Space * (board(w.Film.T) * V(0, 3, 0))
	end
	if not short then
		-- 1: low on the path: the light, and him behind it, bending down to it, the heart and the wings at his back
		f.shot(0, { Cam = { V(3.8, 6.4, 50.5), V(1.8, 5.3, 47) }, Look = { V(0, 4.4, 34), V(0, 3, 35.6) }, Mm = { 18, 21 }, Hand = 0.2, Ease = "Out", Grade = warm })
		-- 2: from the side: he jumps on, and it nearly throws him off
		f.shot(hop, { Cam = { V(-10, 2.8, 44), V(-8, 2.4, 43) }, Look = { V(0, 3.6, 37), V(0, 4, 38) }, Mm = { 22, 25 }, Hand = 0.3, Ease = "InOut" })
		-- 3: up he goes before the heart
		f.shot(kick - 0.05, { Cam = { V(-4.4, 1.3, 51), V(-3.6, 1.5, 49) }, Look = if w.Calm then V(0, 21, 18) else function()
			return w.P(0, 5, 30):Lerp(him(), 0.88)
		end, Mm = if w.Calm then 17 else { 17, 22 }, Hand = 0.5, Ease = "Linear" })
	end
	-- 4: from above, before him: the trunk is a road, the world falls away behind him
	local function ahead(x, high)
		local u = (D1 + (D2 - D1) * span(w.Film.T, above, face)) / B.Long
		return road(f, u + x / B.Long, 0, high)
	end
	f.shot(above, { Cam = if w.Calm then road(f, (D2 + 6) / B.Long, -0.2, 10).Position else function()
		return w.Space * ahead(15 - 3.5 * span(w.Film.T, above, face), 7.4).Position
	end, Look = if w.Calm then road(f, (0.45 * D1 + 0.55 * D2) / B.Long, 0, 2).Position else function()
		return (w.Space * ahead(-3, 2).Position):Lerp(him(), 0.5)
	end, Up = function()
		return ahead(0, 0).UpVector
	end, Mm = if w.Calm then 20 else { 19, 22 }, Hand = 0.4, Ease = "Linear", Grade = if short then warm else nil })
	-- 5: behind him: over the face of the medal, and up into the crown
	local function after(x, high) -- a point that far along the way behind him or before him
		local T = w.Film.T
		local cf = board(math.clamp(T + x, face, inside - 0.06))
		return cf * V(0, high, 0), cf.UpVector
	end
	f.shot(face, { Cam = if w.Calm then V(-44, 150, 62) else function()
		local cf = board(math.min(w.Film.T, inside - 0.16))
		return w.Space * (cf * V(0, 6.5, 13))
	end, Look = if w.Calm then V(-2, 172, 6) else function()
		return w.Space * (after(0.14, 1.5))
	end, Up = function()
		local _, n = after(0, 0)
		return n
	end, Mm = if w.Calm then 20 else { 20, 17 }, Hand = 0.5, Ease = "Linear" })
	-- 6: the crown from before: out he comes, the great wings open behind him, and the lens is thrown back before him
	f.shot(wide, { Cam = if w.Calm then FAR else function()
		return w.Space * lens(w.Film.T)
	end, Look = if w.Calm then V(0, 88, -30) else function()
		return w.Space * (CROWN + V(0, 2, 0)):Lerp(V(0, 88, -30), out(w.Film.T) ^ 1.8)
	end, Mm = { 24, 17 }, Hand = 0.4, Ease = "InOut", Grade = { Tint = f.W0.Tint, Contrast = 0.12, Saturation = 0.12, In = 0.3 } })
	-- 7: a little above him, so that one sees how far down it goes
	f.shot(last, { Cam = { HANG + V(-2.6, 5.6, 10), HANG + V(-1.8, 5.2, 12.6) }, Look = { HANG + V(0, 3.6, 0), HANG + V(0, 3.9, 0) }, Mm = { 24, 21 }, Hand = 0.2, Ease = "Out", Grade = { Tint = f.W0.Tint, Contrast = 0.08, Saturation = 0.12, In = 0.15 } })
end

-- the three that run: his best pets out of the pen, the best one last; friends of theirs where he has not got three
local function runners()
	local list, i, plots = {}, Players.LocalPlayer:GetAttribute("AssignedPlotIndex"), workspace:FindFirstChild("Plots")
	local plot = i and plots and plots:FindFirstChild("Plot_" .. i)
	for _, ped in if plot then plot:GetChildren() else {} do
		local species = ped:GetAttribute("PetSpecies")
		if type(species) == "string" and species ~= "" then
			table.insert(list, { SpeciesId = species, Scale = ped:GetAttribute("PetScale"), MutMod = ped:GetAttribute("PetMut"), Rarity = ped:GetAttribute("PetRarity") })
		end
	end
	local function rank(rp)
		return (PetsConfig.Rarities[rp.Rarity] or PetsConfig.Rarities.Common).Tier or 1
	end
	table.sort(list, function(a, b)
		return rank(a) > rank(b)
	end)
	for _, species in { "CloudPuppy", "WindBunny", "SkyChick" } do
		table.insert(list, Sets.Pet(species))
	end
	local out = {}
	for k = 1, 3 do
		local rp = list[4 - k]
		local wide = Sets.PetWidth(rp)
		rp.Scale = (tonumber(rp.Scale) or 1) * math.clamp(wide, 3, 4.4) / wide -- they run on a bough, and one of them ends in his arms
		out[k] = { rp = rp, size = Sets.PetShape(rp) }
	end
	return out
end

LOOK.Pets = function(f)
	local w, S, me, FX, K, B = f.w, f.S, f.me, f.FX, f.K, f.B
	local pvc = w.St.pvc
	local short, light, full, cloud = w.Short, f.light, f.full, f.W0.Cloud
	local PHI = math.rad(52) -- they run on the bough's front and top
	local BATON = 0.06
	-- the bell, he runs; from before the first pet; beside them; before the heart; it is in; before the tree; the pet comes back; the last picture
	local go, front, along, leap, land, tree, out, last = 1.05, 1.55, 3.25, 4.8, 5.95, 6.1, 6.78, 7.68
	local PASS = { 2.3, 3.58, 4.6 } -- the light leaps to the next one
	local jump = 5.3 -- off the bough, into the heart
	if short then
		go, front, along, leap, land, tree, out, last = -9, -8, -7, 0, 1, 1.12, 1.7, 2.86
		PASS, jump = { -6, -5, 0.12 }, 0.52
	end
	local hit = last + 0.34 -- it lands in his arms
	K.light, K.press, K.gong, K.sink = go - 0.05, go - 0.05, go - 0.05, land
	K.hush, K.beat = land + 0.06, tree + (if short then 0.16 else 0.24)
	K.ride, K.open = K.beat + 0.3, K.beat + 0.04
	K.burst = K.open + 0.12
	f.last, f.tail = last, (if short then 4.08 else 10.28) - last
	local burst = K.burst

	------------------------------------------------ the course
	local L = B.Long
	local at = if w.key == "Bag" then { 0.8, 0.58, 0.37 } else { 0.735, 0.5, 0.26 } -- clear of its gold rings and of the other bough's leaves
	local D = { L - 6, at[1] * L, at[2] * L, at[3] * L, 0.07 * L } -- studs from the heart: the start, where it changes hands, where the last one jumps
	local AT = { go + 0.06, PASS[1], PASS[2], PASS[3], jump }
	local function far(T) -- where the light is
		for i = 1, 4 do
			if T < AT[i + 1] or i == 4 then
				local u = span(T, AT[i], AT[i + 1])
				return D[i] + (D[i + 1] - D[i]) * (if i == 1 then u ^ 1.35 else u)
			end
		end
		return D[5]
	end
	local function lane(d, x) -- a frame on the bark that looks to the heart, x studs to the right of the middle of the way
		local cf = road(f, math.clamp(d / L, 0, 1), PHI, 0, true)
		return cf * CF(x, -0.08 * x * x, 0) * ANG(0, 0, -0.16 * x)
	end
	local GOLDEN = V(0.6, 47.5, 3.5) -- the cleft between the heart's two halves: in there it dives
	local off = lane(D[5], 0)
	local BOW = V(10, 76, 6)
	local function bow(u)
		local a, b = off.Position:Lerp(BOW, u), BOW:Lerp(GOLDEN, u)
		return a:Lerp(b, u), b - a
	end
	local HOLD = V(-1.6, 0, 65) -- where he catches it
	local function lying(x) -- he stands turned to the lens a little; thrown on his back his head comes nearer to it, his feet to the right
		return CFrame.lookAlong(HOLD, V(1, 0, 0.35 - 0.7 * x))
	end
	local team = runners()
	local STAND = CF(0, 1, 3.1 - 0.5 * team[3].size.Z) * ANG(0, math.pi, 0) -- on his belly, its nose at his cheek

	for i, p in team do
		p.side = if i == 2 then -1.5 else 1.5
		p.wait = if i == 1 then D[2] - 4 elseif i == 2 then D[3] - 4 else D[4] - 4
		p.m = pvc and pvc.SpawnAerialPet(p.rp, w.Space * lane(p.wait, p.side), 0, { Walk = true, GroundY = -5000 })
		p.run, p.was = 0, nil
		if p.m then
			pvc.SetRevealPose(p.m, "perk")
		end
	end
	function f.clean()
		for _, p in team do
			if p.m then
				pvc.RemoveRevealPet(p.m)
			end
		end
	end
	local function put(p, cf, gallop) -- cf in the set; gallop: its legs go as far as it has come
		if not p.m then
			return
		end
		if p.was and p.was.X < 5000 then
			p.run += (cf.Position - p.was).Magnitude
		end
		p.was, p.at = cf.Position, cf
		pvc.MoveRevealPet(p.m, w.Space * cf, true)
		if gallop ~= nil then
			pvc.SetRevealGait(p.m, p.run, gallop)
		end
	end
	local function legs(p, pose, air)
		if p.m and (p.pose ~= pose or p.air ~= air) then
			p.pose, p.air = pose, air
			pvc.SetRevealAir(p.m, air == true)
			pvc.SetRevealPose(p.m, pose)
		end
	end

	------------------------------------------------ him
	f.pose(-1, "treeMarks", 0.01)
	f.pose(go - 0.42, "treeSet", 0.2)
	f.steps(go, PASS[1] - 0.2, 0.15, "treeSprintA", "treeSprintB")
	f.pose(PASS[1] - 0.2, "treePass", 0.14)
	f.pose(PASS[1] + 0.1, "treeTrip", 0.1)
	f.pose(PASS[1] + 0.22, "treeFlop", 0.1)
	f.pose(PASS[1] + 0.42, "treeFlopUp", 0.14)
	f.pose(tree, "treeHoldIn", nil, true)
	f.pose(burst + 0.04, "treeJolt", 0.1)
	f.steps(out + 0.12, last, 0.22, "treeOutA", "treeOutB")
	f.pose(last, "treeCatchA", nil, true)
	f.pose(last + 0.16, "treeCatchB", 0.16)
	f.pose(hit, "treeHit", 0.07)
	f.pose(hit + 0.24, "treeLapL", 0.16)
	for i = 1, if short then 1 else 5 do
		f.pose(hit + 0.28 + 0.34 * i, if i % 2 == 1 then "treeLapR" else "treeLapL", 0.26)
	end

	------------------------------------------------ the frame
	w.flame = FX.Fire(1, { Size = 2.4, Color = light:Lerp(full, 0.6), Wake = 0.7 })
	local lit, baton = false, nil
	local function gone(p)
		put(p, AWAY)
	end
	function f.play(T, q)
		local d = far(T)
		q.back = if T < burst then q.back else 42 - 40 * Kit.thrown(span(T, burst, burst + 0.75)) + (q.back - 12) * span(T, burst + 0.7, burst + 1.3)
		q.own = true
		-- who has the light, and what the others do
		local flying = nil
		for i, p in team do
			local from, to = PASS[i], PASS[i + 1] or jump
			if i == 3 and T >= jump then
				if T < land then
					local u = span(T, jump, land)
					local at, way = bow(u)
					put(p, CFrame.lookAlong(at, way, off.UpVector:Lerp(Vector3.yAxis, smooth(2 * u))) * CF(0, -0.4 * p.size.Y * u, 0), true)
					legs(p, "stand", true)
				elseif T < out then
					gone(p)
				elseif T < hit then -- and out again, high over the meadow, head over heels
					local u = span(T, out, hit)
					local at = GOLDEN:Lerp(HOLD, u ^ 0.8) + V(48 * u * (1 - u), (GOLDEN.Y - 3.4) * u + 48 * u - (GOLDEN.Y - 3.4 + 48) * u * u + 3.4 * u, 0)
					local way = V(HOLD.X, 3, HOLD.Z) - at
					put(p, CFrame.lookAlong(at, V(way.X, 0.25 * way.Y, way.Z)) * CF(0, 0.5 * p.size.Y, 0) * ANG(-2 * math.pi * smooth(span(u, 0.12, 0.8)), 0, 0) * CF(0, -0.5 * p.size.Y, 0), true)
					legs(p, "stand", true)
				else
					local x = span(T, hit, hit + 0.26)
					local lick = 0.12 * math.sin((T - hit) * 17)
					put(p, lying(1) * CF(0, 2.4 * (1 - smooth(x)), lick - 2.2 * (1 - smooth(x))) * STAND * ANG(-0.1 - 0.08 * math.sin((T - hit) * 17), 0, 0), false)
					legs(p, if x < 1 then "stand" else "nuzzle", false)
				end
			elseif T < tree then
				local mine = T >= from + 0.1 and T < to
				local lead = 4.4 * (1 - smooth(span(T, from - 0.12, from + 0.12)))
				local at = if T < from + 0.1 then math.min(p.wait, d - lead) elseif T < to then d else nil
				if at then
					local turn = smooth(span(T, from - 0.42, from - 0.12))
					put(p, lane(at, p.side * (1 - 0.6 * span(T, from + 0.1, from + 0.5))) * ANG(0, math.rad(150) * (1 - turn) * (if p.side > 0 then 1 else -1), 0), at < p.wait - 0.01)
					legs(p, if at < p.wait - 0.01 then "stand" else "perk", false)
				else -- it has passed it on: a few steps more, and it jumps for joy
					local t = T - to
					local v = (D[i + 1] - D[i + 2]) / (AT[i + 2] - AT[i + 1])
					local rest = d and D[i + 2] - 0.24 * v * (1 - math.exp(-t / 0.24))
					put(p, lane(rest, p.side * (0.4 + 1 * smooth(t / 0.3))), t < 0.5)
					legs(p, if t < 0.5 then "stand" else "hop", false)
				end
				if mine then
					flying = p
				end
			elseif T < last then
				gone(p)
			else -- the other two come running for him
				local side = if i == 1 then -1 else 1
				local x = smooth(span(T, hit + 0.3 + 0.16 * i, hit + 0.95 + 0.16 * i))
				local from2, to2 = HOLD + V(side * 15, 0, -7), HOLD + V(if i == 1 then -7.2 else 5, 0, if i == 1 then -1.6 else -2.4)
				local at = from2:Lerp(to2, x)
				local bounce = if x >= 1 then 1.1 * math.abs(math.sin((T + 0.13 * i) * 8.5)) else 0
				put(p, CFrame.lookAt(at, V(HOLD.X - 1, 0, HOLD.Z)) + V(0, bounce, 0), x < 1)
				legs(p, if x < 1 then "stand" else "perk", false)
			end
		end
		-- the light: in his hand, before a nose, or on its way between them
		local function held(p)
			return p.at * V(0, 0.62 * p.size.Y, -0.5 * p.size.Z - 0.9)
		end
		baton = nil
		if T < land then
			local p = nil
			for i, t in PASS do
				if T >= t - 0.1 then
					local to = held(team[i])
					local a = if i == 1 then f.hand or to else held(team[i - 1])
					local u = smooth(span(T, t - 0.1, t + 0.12))
					p = a:Lerp(to, u) + (if u < 1 then lane(d, 0).UpVector * (5 * u * (1 - u)) else Vector3.zero)
				end
			end
			baton = p
		end
		Kit.thread(B, math.max(if T >= go then L - d else 0, 0), true)
		-- him
		me.Look = nil
		if T < front + 5 and T < along then
			local run = d
			if T > PASS[1] then -- his feet stay behind the light
				run = D[2] - 7.5 * (1 - math.exp(-(T - PASS[1]) / 0.22))
			end
			me.Feet = w.Space * lane(if T < go then D[1] else run + 2.2, 0)
			me.Look = if T > PASS[1] + 0.4 and team[1].at then w.Space * team[1].at.Position else nil
		else
			local u = smooth(span(T, out, last))
			local at = HOLD + V(0.6, 0, -9 * (1 - u))
			local ball = if T >= out and T < hit and team[3].at then team[3].at.Position else V(0, 50, 4)
			if T < hit then
				local way = (ball - at) * V(1, 0, 1)
				local want = V(0.12, 0, -1):Lerp(way.Unit, smooth(span(T, out + 0.1, out + 0.6)))
				if T > last - 0.25 then
					want = want:Lerp(V(1, 0, 0.35), smooth(span(T, last - 0.25, last)))
				end
				me.Feet = w.Space * CFrame.lookAlong(at, want.Unit)
				me.Look = w.Space * ball
			else
				local x = smooth(span(T, hit, hit + 0.26))
				me.Feet = w.Space * lying(x) * CF(0, 0.7 * math.sin(math.pi * x), 1.2 * x)
				me.Look = if T > hit + 0.5 then nil else w.Space * ball
			end
		end
		me:Mode(if T >= hit then "lie" elseif T >= burst and T < out + 0.2 then "flare" else "idle")
		local s = f.shots[w.Film:Shot()]
		if s.Up and not w.Calm then
			s.Roll = upright(s.Cam(), s.Look(), w.Space:VectorToWorldSpace(s.Up(T)))
		end
		-- lamp, meadow and wings
		q.lamp = if baton then w.Space * baton else w.Space * V(3, 8, 68)
		q.power, q.range, q.color = if T < land then 1.1 elseif T < last then 0.6 else 0.9, if T < land then 26 else 34, if T < land then full:Lerp(WHITE, 0.3) else GOLD:Lerp(WHITE, 0.5)
		if T >= last then
			q.k = 128 / w.wide
		end
		local ball = if T >= out and T < hit then team[3].at else nil
		local fire = ball ~= nil or baton ~= nil and T >= go
		if fire or lit then
			lit = fire
			w.flame.Set(w.Space * (if ball then ball.Position else baton or GOLDEN), fire, w.Space:VectorToWorldSpace(if ball then V(0, 0.3, 1) else lane(d, 0).LookVector))
		end
	end
	function f.late(_, film) -- the light in his hand, and the little medal it is
		local T = film.T
		f.hand = w.Space:PointToObjectSpace(me.Hand.Position) + lane(far(T), 0).UpVector * 1
		local at = if T < PASS[1] - 0.1 then f.hand else baton
		local m = S.small
		if at and T < land then
			if math.abs(m:GetScale() - BATON) > 1e-3 then
				m:ScaleTo(BATON)
			end
			local eye = w.Space:PointToObjectSpace(workspace.CurrentCamera.CFrame.Position) - at
			m:PivotTo(w.Space * CFrame.lookAlong(at, -eye, lane(far(T), 0).UpVector) * ANG(0, 0.5 * math.sin(T * 7), 0) * CF(0, 20 * BATON, 0))
			S.lamp.Parent.Position = w.Space * at
		end
		local to = if at and T < land then w.Folder else nil
		if m.Parent ~= to then
			m.Parent = to
		end
	end

	------------------------------------------------ the sounds, what flies about
	f.sound(0, "CueWonder", { Land = burst })
	if not short then
		f.sound(0.15, "Heartbeat", { Volume = 0.7, Pitch = 0.7 })
		f.sound(go - 0.45, "BreathIn", { Volume = 0.7 })
		f.cue(K.gong, { Sfx = "BellToll", Opts = { Volume = 0.8, Pitch = 1.3 }, Shake = { 0.6, 0.25 }, Do = function() -- its own medal is the bell they start by
			FX.Burst("TreeGong", function()
				return FXKit.layers(R.embers(40, 70), R.twinkles(16))
			end, w.Space * (B.End + V(0, -20, 8)), light, 1)
		end })
		f.sound(go + 0.05, "LaunchWhoosh", { Volume = 0.6 })
		f.cue(go + 0.02, { Do = function()
			local cf = w.Space * lane(D[1], 0)
			FX.Dust({ At = cf * V(0, 0.4, 1), N = 9, R = 0.8, Out = 14, S0 = 0.8, S1 = 3, Life = 0.6, Color = WHITE:Lerp(light, 0.3), Alpha = 0.45 })
		end })
		f.cue(PASS[1] + 0.3, { Sfx = "BodyThud", Opts = { Volume = 0.7 }, Shake = { 0.4, 0.2 }, Do = function()
			local cf = me.Root.CFrame
			FX.Dust({ At = cf.Position, N = 9, R = 1, Out = 12, S0 = 0.8, S1 = 3, Life = 0.6, Color = WHITE:Lerp(light, 0.3), Alpha = 0.45 })
		end })
	end
	for i = if short then 3 else 1, 3 do
		local t = PASS[i]
		f.cue(t, { Sfx = "HarpNote", Opts = { Pitch = ({ 1, 1.26, 1.5 })[i], Volume = 0.9 }, Do = function()
			local p = team[i]
			if p.at then
				FX.Burst("TreePass" .. i, function()
					return FXKit.layers(Kit.glints(12), R.embers(14, 14))
				end, w.Space * (p.at * V(0, 0.62 * p.size.Y, -0.5 * p.size.Z)), light, 1)
			end
		end })
		f.sound(t + 0.06, if i == 2 then "PetJoy" else "PetGreet", { Volume = 0.7 })
		f.sound(t + 0.12, "WhooshFast", { Volume = 0.6, Pitch = 0.95 + 0.1 * i })
	end
	f.sound(PASS[3] + 0.2, "RiserShort", { Land = land - PASS[3] - 0.2 })
	f.sound(jump, "WhooshBy", { Land = land - jump })
	f.cue(land, { Sfx = "HitMagic", Shake = { 0.9, 0.35 }, Do = function() -- into the gold like into water
		w.pulse = 0.9
		w.Flash(GOLD:Lerp(light, 0.3), 0.1)
		FX.Burst("TreeSink", function()
			return FXKit.layers(R.twinkles(18), R.embers(40, 50))
		end, w.Space * GOLDEN, GOLD:Lerp(light, 0.4), 1)
		FX.Chunks({ At = w.Space * GOLDEN, N = 26, R = 2, Dir = V(0, 1, 0.25), Spread = 0.7, Speed = 38, Size = { 0.4, 1.5 }, Life = 1, G = 54, Colors = { GOLD, rgb(255, 232, 150), light } })
	end })
	f.sound(land + 0.02, "WaterSplash", { Volume = 0.5, Pitch = 1.2 })
	f.sound(K.hush, "Hush", { For = K.beat - K.hush, To = 0.05 })
	f.cue(K.beat, { Sfx = "HitBoom", Shake = { 1.5, 0.6 }, Do = function()
		w.pulse = 1.5
		FX.Ring({ At = w.P(0, 0.5, 2), R0 = 22, R1 = 170, Sec = 0.85, H = 9, Color = GOLD:Lerp(full, 0.35) })
		FX.Dust({ At = w.P(0, 4.5, 12), N = 14, R = 9, Out = 70, S0 = 2, S1 = 8, Life = 0.9, Color = rgb(226, 200, 156):Lerp(full, 0.15), Alpha = 0.6 })
	end })
	f.sound(K.beat, "Heartbeat", { Volume = 1.4, Pitch = 0.5 })
	f.cue(burst, { Sfx = "WingUnfurl", Shake = { 1, 0.7 }, Do = function()
		w.Flash(light:Lerp(WHITE, 0.65), 0.14)
		S.wings.burst = { t = 0, secs = 1, color = light }
		FX.Burst("TreeGrow", function()
			return FXKit.layers(R.twinkles(24), R.embers(36, 160), Kit.down())
		end, w.Space * (Kit.HUB + V(0, 60, Kit.BACK + 12)), light, 1)
		FX.Puffs({ At = w.P(0, -60, 0), N = if w.Calm then 3 else 5, R = 130, Out = 300, S0 = 0.5, S1 = 1.8, Life = 1.2, Color = cloud, Flat = true })
	end })
	f.sound(burst + 0.02, "ChoirHit", { Volume = 0.6 })
	f.cue(out, { Sfx = "WhooshBig", Do = function() -- the heart gives it back
		w.pulse = math.max(w.pulse, 0.8)
		FX.Burst("TreeOut", function()
			return FXKit.layers(R.twinkles(16), R.embers(40, 60))
		end, w.Space * GOLDEN, GOLD, 1)
		FX.Chunks({ At = w.Space * GOLDEN, N = 20, R = 2, Dir = V(0, 1, 0.5), Spread = 0.6, Speed = 42, Size = { 0.4, 1.5 }, Life = 1, G = 54, Colors = { GOLD, rgb(255, 232, 150), light } })
	end })
	f.sound(out + 0.08, "PetYelp", { Volume = 0.6 })
	f.sound(out + 0.3, "WhooshBy", { Land = hit - out - 0.3, Volume = 0.8 })
	f.cue(hit, { Sfx = "BodyThud", Opts = { Volume = 0.8 }, Shake = { 0.7, 0.3 }, Do = function()
		FX.Dust({ At = w.Space * (HOLD + V(-1, 0.6, 0)), N = 14, R = 1.4, Out = 18, S0 = 1, S1 = 4, Life = 0.7, Color = WHITE:Lerp(light, 0.15), Alpha = 0.5 })
		FX.Chunks({ At = w.Space * (HOLD + V(-1.6, 0.6, 0.6)), N = 12, R = 1.2, Dir = V(-0.3, 1, 0.3), Spread = 0.7, Speed = 18, Size = { 0.15, 0.5 }, Life = 0.8, G = 50, Colors = { rgb(104, 204, 84), rgb(150, 226, 110), light } })
	end })
	f.sound(hit + 0.2, "PetJoy")
	if not short then
		f.sound(hit + 0.72, "PetGreet", { Volume = 0.8, Pitch = 1.12 })
		f.sound(hit + 0.95, "CrowdPets", { Volume = 0.5 })
	end
	f.sound(last + 0.3, "ChoirSwell", { Volume = 0.5 })

	------------------------------------------------ the lens
	local warm = { Tint = f.W0.Tint, Contrast = 0.12, Saturation = 0.14, In = 0.2 }
	local function light_()
		return w.Space * (if w.Film.T < land then baton or f.hand or GOLDEN else GOLDEN)
	end
	local function up() -- the bark they run on is the floor of the picture
		return lane(far(w.Film.T), 0).UpVector
	end
	if not short then
		-- 1: low beside him: on his marks, the bell, and he is off past the lens
		local s0 = lane(D[1], 0)
		local function him()
			return if w.Calm then w.Space * (s0 * V(0, 2.3, -2)) else w.Space * (lane(far(math.min(w.Film.T, go + 0.3)) + 1.2, 0) * V(0, 2, 0)) -- then he runs out of the picture
		end
		f.shot(0, { Cam = if w.Calm then s0 * V(-6, 1.4, -7.9) else function()
			return w.Space * (s0 * V(-6.4, 2, -7):Lerp(V(-6, 1.8, -7.6), smooth(w.Film.T / front)))
		end, Look = him, Up = function()
			return s0.UpVector
		end, Roll = upright(s0 * V(-6, 1.4, -7.9), s0 * V(0, 1.8, -1), s0.UpVector), Mm = { 22, 25 }, Hand = 0.25, Ease = "Out", Grade = warm })
		-- 2: before the first pet: he comes running, holds it out, and lies flat
		local s1 = lane(D[2] - 4, 0)
		f.shot(front, { Cam = { s1 * V(-3.6, 3.4, -10), s1 * V(-2.4, 1.5, -11) }, Look = { s1 * V(0.4, 2.6, 6), s1 * V(0.3, 1.6, 0) }, Roll = upright(s1 * V(-3.3, 3, -10.8), s1 * V(0.3, 2, 4.5), s1.UpVector), Mm = { 21, 24 }, Hand = 0.4, Ease = "InOut" })
		-- 3: beside them, on the bough with the leaves in the way from higher up
		local SIDE = if w.key == "Bag" then V(-10.5, 8, 0) else V(-13.5, 3.4, 0)
		local mid = lane(if w.key == "Bag" then 0.5 * (D[3] + D[4]) + 4 else D[3] - 5, 0) -- Reduced Motion: the one place the lens stands at
		f.shot(along, { Cam = if w.Calm then mid * (SIDE * 1.55) else function()
			return w.Space * (lane(far(w.Film.T) - 1.5, 0) * SIDE)
		end, Look = if w.Calm then mid * V(0, 1.8, 0) else function()
			return w.Space * (lane(far(w.Film.T) - 1, 0) * V(0, 1.9, 0))
		end, Up = up, Mm = if w.Calm then 20 else { 21, 24 }, Hand = 0.45, Ease = "Linear" })
	end
	-- 4: before the heart: the last one comes down the bough and jumps
	f.shot(leap, { Cam = { V(-5, 61, 30), V(-3, 60, 25) }, Look = if w.Calm then V(8, 50, 0) else function()
		return w.P(4, 48, 2):Lerp(light_(), 0.55)
	end, Mm = if w.Calm then 19 else { 31, 23 }, Hand = 0.35, Ease = "InOut", Grade = if short then warm else { Tint = f.W0.Tint, Contrast = 0.12, Saturation = 0.12, In = 0.3 } })
	-- 5: low behind him: the wings fly open, and here it comes again
	local function back(T)
		return smooth(span(T, out, last))
	end
	f.shot(tree, { Cam = if w.Calm then V(7, 2.2, 82) else function()
		return w.P(8 - 2 * back(w.Film.T), 2.2, 80 + back(w.Film.T))
	end, Look = if w.Calm then V(2, 28, 20) else function()
		local T = w.Film.T
		local ball = if T >= out and team[3].at then w.Space * team[3].at.Position else w.P(0, 50, 6)
		return w.P(2, 25, 10):Lerp(ball, 0.26 * smooth(span(T, out, out + 0.4)))
	end, Mm = { 16, 17 }, Hand = 0.4, Ease = "Linear" })
	-- 6: it has him on his back
	f.shot(last, { Cam = { HOLD + V(1.8, 1.5, 13.5), HOLD + V(-1.6, 1.7, 10.4) }, Look = { HOLD + V(-0.4, 5.2, 0), HOLD + V(-1.3, 4, 0) }, Mm = { 19, 22 }, Hand = 0.25, Ease = "Out", Grade = { Tint = f.W0.Tint, Contrast = 0.08, Saturation = 0.14, In = 0.15 } })
end

return Looks
