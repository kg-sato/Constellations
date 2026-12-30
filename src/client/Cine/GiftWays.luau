--!nocheck
-- Cine/GiftWays (2026-12-24, docs/FILM_VARIETY.md section 10): the two other short stories of a gift with pets in it. They take turns
-- with the meteor of Cine/SetsGift on the same set, which hands over its own tools (kit).
-- 2 "The runaway": the gift has the pets' feet under it; with a pet that has none it hops, and that one's tail is out at the back. It gallops over the lens, he is after its ribbon and always a hand short; he
-- throws himself on it, sits the wrong way round on the rim of its lid and pulls the ribbon off (the presses), and with every pull the
-- lid jumps and they look out under him. Then the lid flies up like a catapult, the gift trips over its ribbon and falls on its face,
-- the pets roll out of it head over heels, and he sits there tied up like a present until the rarest unwraps him.
-- 3 "The balloons": the gift floats away on a bunch of balloons. He flies up, hangs on the ribbon like a bell-ringer, and with every
-- pull (the presses) a balloon goes: they sink, faster and faster, it bounces off the meadow, turns over in the air and comes down over
-- him, open side down. Dark; somebody opens his eyes behind him; then the light comes in under the rim, and he holds it up with
-- trembling arms. At least he thinks so. One take, the lens goes down with him and comes out under the rim with him.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local QteUI = require(script.Parent.Parent:WaitForChild("UI"):WaitForChild("QteUI"))
local FilmSpeed = require(script.Parent:WaitForChild("FilmSpeed"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local R, TX = FXKit.recipe, FXKit.T
local V, CF, ANG, rad, PI = Vector3.new, CFrame.new, CFrame.Angles, math.rad, math.pi
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, CLOUD, LAMP = Color3.new(1, 1, 1), Color3.fromRGB(246, 243, 253), Color3.fromRGB(255, 236, 208)
local GONE = CF(0, -900, 0)

------------------------------------------------------------------------------------------------------------ what both need

-- a pet read off its parts as it stands, in its own space (its front is -Z): half its width, its lowest point and its height, its front
-- and its back, its eyelids, its nose, and every part of it by name
local function gauge(st, species, scale)
	local m = st.pvc.BuildPetModel(species, scale, "None", true)
	local base, boxes = m:GetPivot(), {}
	local b = { half = 0, low = 99, tall = 0, front = 0, back = 0, lids = {}, parts = {} }
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") then
			local at, h = base:PointToObjectSpace(p.Position), p.Size / 2
			if string.find(p.Name, "^Lid[LR]$") then
				table.insert(b.lids, { at, h })
			elseif p.Transparency < 1 then
				table.insert(boxes, { at, h })
				b.parts[p.Name] = { at, h }
				b.half, b.low, b.tall = math.max(b.half, math.abs(at.X) + h.X), math.min(b.low, at.Y - h.Y), math.max(b.tall, at.Y + h.Y)
				b.front, b.back = math.max(b.front, h.Z - at.Z), math.max(b.back, h.Z + at.Z)
			end
		end
	end
	m:Destroy()
	b.eye = if #b.lids == 2 then (b.lids[1][1] + b.lids[2][1]) / 2 else V(0, 0.7 * b.tall, -b.front)
	local y, z = b.eye.Y - 0.13 * (b.tall - b.low), -b.eye.Z
	for _, e in boxes do -- as far as it reaches forward a little below its eyes
		if math.abs(e[1].X) < e[2].X and math.abs(e[1].Y - y) < e[2].Y then
			z = math.max(z, e[2].Z - e[1].Z)
		end
	end
	b.nose = V(0, y, -z)
	return b
end

-- what a film needs before anything else: the pets as SetsGift takes them (the three rarest, the rarest last, larger than life), the
-- colours, the shut gift, and the state of the pull. tallest = how high the rarest has to be, if it can
local function pack(w, kit, K)
	local d, S, st = w.Data, w.Set, w.St
	local skin, all = kit.SKINS[d.Skin or "Gift"] or kit.SKINS.Gift, {}
	for _, p in d.Pets or {} do
		if type(p) == "table" and type(p.SpeciesId) == "string" then
			table.insert(all, p)
		end
	end
	local function rarity(p)
		return PetsConfig.Rarities[p and p.Rarity or ""] or { Tier = 1, Reveal = "Pop" }
	end
	table.sort(all, function(a, b)
		return rarity(a).Tier < rarity(b).Tier
	end)
	local pets = table.move(all, math.max(#all - 2, 1), #all, 1, {})
	local best = pets[#pets]
	w.kit, w.K, w.skin, w.all, w.cash = kit, K, skin, all, kit.cash(d)
	w.rare, w.reveal = Sets.RarityColor(best and best.Rarity), rarity(best).Reveal
	w.power, w.extra, w.acts, w.mine, w.now, w.real = 0, {}, {}, {}, 0, 0
	w.tug = { k = 0, jerk = 0, power = 0, at = -9, side = 1, taps = 0, seen = 0, hop = 0, up = 0, open = 0, far = 0, real = 0, from = 0, peak = 0, gone = false }
	for i, list in { S.wrap, S.rib, S.orn, S.gem } do
		Sets.Paint(list, skin[i])
	end
	Sets.Paint(S.star, skin[2]:Lerp(WHITE, 0.2))
	for _, b in S.cloth do
		b.Color, b.Enabled = ColorSequence.new(skin[2]:Lerp(WHITE, 0.08)), true
	end
	kit.pleats(w)
	for i = 1, S.spans do
		local b = S.strands[1].beams[i]
		b.TextureMode, b.TextureLength = Enum.TextureMode.Stretch, 1
	end
	for _, list in { S.shafts, S.leaks, S.seam } do
		for _, b in list do
			b.Color, b.Enabled = ColorSequence.new(WHITE:Lerp(w.rare, 0.3), w.rare), false
		end
	end
	for _, m in S.walls do
		m.Parent = w.Folder
	end
	S.floor.Parent, S.lid.Parent, S.bow.Parent = w.Folder, w.Folder, w.Folder
	for _, m in S.tufts do
		m.Parent = nil
	end
	for _, c in S.chutes do
		c.m.Parent = nil
	end
	w.pets = {}
	for i, p in pets do
		local rp, last = table.clone(p), i == #pets
		local real, shape = Sets.PetWidth(rp), Sets.PetShape(rp)
		local mean = math.sqrt(real * shape.Y)
		local size = math.clamp(mean * 1.6, 7, 9) * (if last then 1 else 0.55)
		local k = math.min(size / mean, 1.2 * size / math.max(real, shape.Y))
		rp.Scale = (tonumber(rp.Scale) or 1) * k
		w.pets[i] = { rp = rp, src = p, b = gauge(st, rp.SpeciesId, rp.Scale), color = Sets.RarityColor(p.Rarity), last = last }
	end
	w.star = w.pets[#w.pets]
end

-- they are there from the first picture on: inside, where nobody sees them
local function spawn(w)
	for _, p in w.pets do
		p.m = w.St.pvc.SpawnAerialPet(p.rp, w.Space * CF(0, 12, 0), 0, { Walk = true, GroundY = w.P(0, 0, 0).Y })
		if p.m then
			w.St.pvc.SetRevealAir(p.m, true)
			w.kit.veil(w.St, p)
		end
	end
end

local function book()
	local cues, shots = {}, {}
	local function cue(t, o)
		o.At = t
		table.insert(cues, o)
	end
	return cues, shots, cue, function(t, key, opts)
		cue(t, { Sfx = key, Opts = opts })
	end, function(t, o)
		o.At = t
		table.insert(shots, o)
	end
end

-- the prompt, as in SetsGift: as many presses, as long
local function ask(w, cue, at) -- at = where on the screen, else as in SetsGift
	local K, PULL = w.K, w.kit.PULL
	cue(0, { Sfx = "CueGift", Real = true, Opts = { Land = K.pull + K.burst - w.hold + PULL * FilmSpeed.Rate() } }) -- as if nobody pressed; it is aimed again when the ribbon gives
	cue(K.pull, { Sfx = "RibbonUnwrap", Do = function(film)
		local g = w.tug
		g.from = film.Real
		g.q = QteUI.Start({ Kind = "Mash", At = at or UDim2.fromScale(0.5, 0.74), Seconds = PULL, Need = 10, OnTap = function()
			g.taps += 1
		end })
	end })
end

-- the pull. The film's clock stands still until the ribbon gives; the picture lives on, in real seconds. each(power) = what a press
-- does (1), or he by himself while nobody presses (0.5). far = how far it has come, by the presses or by the clock. Returns the scene second
local function haul(w, film, each)
	local g, K, T, q, PULL = w.tug, w.K, film.T, w.tug.q, w.kit.PULL
	local dt = film.Real - g.real
	g.real = film.Real
	local took = film.Real - g.from
	if q and not g.gone and T >= w.hold then
		if not q.Done and T < K.burst then
			film.T, film.Hold, T = w.hold, 1, w.hold
			local left = K.burst - T + math.min(PULL - took, if g.taps > 2 then took * (1 - q.Value) / q.Value else PULL)
			if g.peak == 0 and left < 2 then -- the swell into the burst begins two seconds before it
				g.peak = film.Real + left
				w.Sfx("RiserReverse", { Land = left, Volume = 0.6 })
			end
		else
			g.gone, film.Hold, w.power = true, nil, math.max(0, (q.Value - 0.25) / 0.75) -- nobody pulled: a quarter
			if q.Done then
				local left = (K.burst - T) / FilmSpeed.Rate()
				w.Sfx("RibbonUnwrap")
				if math.abs(film.Real + left - g.peak) > 0.3 then
					w.Sfx("RiserReverse", { Land = left, Volume = 0.6 })
				end
				if q.Value >= 0.999 then -- it gives sooner than the music was told
					w.Sfx("CueGift", { Land = left })
				end
			else -- a skip, or a frame so long that it slept through it
				q:Stop()
			end
		end
	end
	local on = T >= K.pull and T < K.burst and not g.gone
	local power = if g.taps > g.seen then 1 elseif on and film.Real - g.at > 0.6 then 0.5 else 0
	g.seen = g.taps
	if power > 0 and on then
		g.at, g.power, g.side = film.Real, power, -g.side
		w.Sfx("ClothRush", { Volume = (0.25 + 0.4 * g.k) * power, Pitch = 1.1 + 0.6 * g.k })
		each(power)
	end
	local age = film.Real - g.at
	g.k += ((if q then q.Value else 0) - g.k) * math.min(1, dt * 10)
	g.jerk = if T >= K.pull and T < K.burst then g.power * math.min(1, age * 20) * math.exp(-6 * age) else 0
	if on and q then
		g.far = math.max(g.far, g.k, took / PULL)
	end
	g.up -= 80 * dt
	g.hop = math.max(0, g.hop + g.up * dt)
	g.up = if g.hop > 0 then g.up else 0
	return T
end

-- who the pets are and the other rewards: at the places of SetsGift, and as long to read. Returns when that is done (they cheer), the length,
-- and where a skip goes to
local function tell(w, cue, cheer)
	local K, st = w.K, w.St
	local won, step = w.Data.Tiles or {}, 0.22
	local named = math.max(K.named, w.kit.who(w, cue, K.word, w.all), K.won + step * (math.min(#won, 4) - 1) + 1.1)
	cue(K.word + 0.02, { Sfx = if w.reveal == "Blackout" then "RevealSecret" elseif w.reveal == "DarkOrbit" then "RevealMythic" elseif w.reveal == "GoldBeam" then "RevealLegendary" else "PetJoy", Opts = { Volume = 0.8 } })
	if #won > 0 then
		cue(K.won, { Keep = true, Do = function()
			st.cine.Won(won, step)
		end })
	end
	cue(named, { Sfx = "Fanfare", Opts = { Volume = 0.6 }, Do = function()
		for _, p in w.pets do
			if p.m then
				st.pvc.SetRevealPose(p.m, if p == w.carries then "perk" else "hop")
			end
		end
		w.FX.Burst("GiftCheer", function()
			return FXKit.layers(w.kit.paper(30, w.skin[1], w.skin[2]), R.twinkles(10))
		end, cheer(), w.rare, 1)
	end })
	local length = K.Length + named - K.named
	return named, length, length - 1.9
end

-- lays ribbon j of the set as cloth through at(s), s = 0..1: wide = its width, flat = the way its width lies at the start, turn(s) = its
-- twist, arm = how far its curves bulge (a third of a chord; 0.39 for quarters of a circle). wide may be a function of s, too
local function lay(w, j, at, wide, flat, turn, arm)
	local r, now, width, SPANS = w.Set.strands[j], at(0), wide, w.Set.spans
	local before = now
	for i = 0, SPANS do
		local after = if i < SPANS then at((i + 1) / SPANS) else now * 2 - before
		local way = after - before
		way = if way.Magnitude > 0.01 then way.Unit else V(0, 1, 0)
		flat -= way * flat:Dot(way)
		flat = if flat.Magnitude > 0.05 then flat.Unit else way:Cross(V(0.3, 0.2, 1)).Unit
		wide = if type(width) == "function" then width(i / SPANS) else width
		local cf = CFrame.fromMatrix(now, way, flat) * ANG(if turn then turn(i / SPANS) else 0, 0, 0)
		r.ends[i + 1].CFrame = cf
		if i > 0 then
			r.beams[i].Width1 = wide
		end
		if i < SPANS then
			local b, bulge = r.beams[i + 1], (after - now).Magnitude * (arm or 1 / 3)
			b.Width0, b.CurveSize0, b.CurveSize1 = wide, bulge, bulge
		else -- the swallow-tail
			local q = wide / 4
			for k, side in { 1, -1 } do
				local b = r.beams[SPANS + k]
				r.points[2 * k - 1].CFrame, r.points[2 * k].CFrame = cf * CF(0, side * q, 0), cf * CF(wide * 0.75, side * q * 1.9, 0)
				b.Width0, b.Width1 = 2 * q, 0.05
			end
		end
		before, now = now, after
	end
end

local function ribbons(w, on)
	for j, r in w.Set.strands do
		local want = on[j] == true
		if r.lit ~= want then
			r.lit = want
			for _, b in r.beams do
				b.Enabled = want
			end
		end
	end
end

-- a ribbon in the wind: from `from` along `way` (as long as that is), waves running down it
local function blown(from, way, now, amp)
	local side = way:Cross(V(0, 1, 0))
	side = if side.Magnitude > 0.01 then side.Unit else V(1, 0, 0)
	return function(s)
		local a = 7 * s - 11 * now + from.X
		return from + way * s + (side * math.sin(a) + V(0, 0.6 * math.cos(0.8 * a), 0)) * (amp * s)
	end
end

-- the same box as in SetsGift: the lid shut to `open` radians round its edge at -Z (nil = the lid is somewhere else)
local function put(w, box, lid)
	local S = w.Set
	local world = w.Space * box
	S.floor:PivotTo(world)
	for i, m in S.walls do
		m:PivotTo(world * ANG(0, (i - 1) * PI / 2, 0) * CF(0, 0, -22))
	end
	S.lid:PivotTo(w.Space * lid)
	S.bow:PivotTo(w.Space * lid * CF(0, 5, 0))
end
local function lidOf(box, open)
	return box * CF(0, 36, -26) * ANG(-open, 0, 0) * CF(0, 0, 26)
end

-- a pet that rolls head over heels: its middle over the floor at `at`, turned by tip; upright at every full turn
local function rolling(p, at, yaw, tip)
	local a, d = (p.b.tall - p.b.low) / 2, (p.b.front + p.b.back) / 2
	return CF(at + V(0, a * math.abs(math.cos(tip)) + d * math.abs(math.sin(tip)), 0)) * ANG(0, yaw, 0) * ANG(-tip, 0, 0) * CF(0, -p.b.low - a, 0)
end

-- the light and the air of SetsGift
local function weather(w)
	local FX = w.FX
	return w.kit.LOOK, function()
		FX.Air({ tex = TX.petal or TX.feather, Box = V(120, 70, 120), rate = 18, life = NumberRange.new(2.6, 4.4), size = FXKit.seq({ 0.5, 0.7, 0.6 }, 0.3), alpha = FXKit.fade(0.1, 0.15, 0.6), speed = NumberRange.new(2, 7), accel = V(2, -2, 0),
			spin = NumberRange.new(-90, 90), spread = Vector2.new(180, 180), color = ColorSequence.new(Color3.fromRGB(255, 196, 226)) })
		w.Me:Mode("idle")
	end
end

local function coins(tex)
	return function()
		return FXKit.layers({ n = 28, spec = { tex = tex, light = 0, influence = 0, color = ColorSequence.new(WHITE), life = NumberRange.new(1.2, 2), size = FXKit.seq({ 2.4 }, 0.8), alpha = FXKit.fade(0, 0.03, 0.85),
			speed = NumberRange.new(40, 120), drag = 1.4, accel = V(0, -55, 0), spin = NumberRange.new(-300, 300) } })
	end
end

-- a small thing of this film alone: it goes with it
local function mine(w, m)
	table.insert(w.mine, m)
	return m
end

-- everything of the set as SetsGift expects it
local function clean(w)
	local S = w.Set
	if w.tug.q then
		w.tug.q:Stop()
	end
	for _, list in { w.pets, w.feet or {} } do
		for _, p in list do
			if p.m then
				w.St.pvc.RemoveRevealPet(p.m)
			end
		end
		table.clear(list)
	end
	w.kit.pleats(w)
	for _, m in w.mine do
		m:Destroy()
	end
	table.clear(w.mine)
	S.open, S.lidOn, S.glow.Brightness = nil, nil, 0
	for _, c in S.chutes do
		c.on = nil
	end
	for _, list in { S.shafts, S.leaks, S.seam } do
		for _, b in list do
			b.Enabled = false
		end
	end
	for _, r in S.strands do
		r.lit = nil
	end
end

------------------------------------------------------------------------------------------------------------ 2: the runaway

local Run = { Clean = clean }
local K2 = { over = 1.2, dive = 1.9, sits = 2.62, pull = 2.85, burst = 3.27, trip = 3.5, stumble = 3.6, down = 4.18, cut = 4.5, lands = 4.76, bow = 5.02, up = 5.14, word = 4.7, won = 5.05, named = 6.05, Length = 7.75 }
local LIFT, HIP = 20, 14 -- its middle over the grass while it runs (its underside is at 11), and how high the feet's hips are: in its floor
local WIDE = 23 -- as far to the side as the feet may stand
local LOW, BACK = 9, 20.5 -- its underside and the inside of its back wall, from its middle
local RING, SPEED = 42, 44 -- while he pulls it runs in a circle
local LENS1 = -48 -- where the lens lies in the grass
local X0 = 16 -- where it falls
local STAGE2 = CF(19, 0, -46) * ANG(0, PI, 0) -- the last picture: +Z to the lens, the mouth of the box 14 studs behind it
local SEAT = V(-2.5, 8, 25.4) -- on the rim of the lid
local AJAR = 0.1 -- the lid stands open by so much when he begins to pull, and by twice as much at the end

-- his poses, degrees
local function deg(x, y, z)
	return V(x, y or 0, z or 0)
end
local CHASE = { Waist = deg(12), Neck = deg(40), RArm = deg(174, 0, 8), RElbow = deg(4), LArm = deg(30, 0, -26), LElbow = deg(30), LLeg = deg(-10, 0, -6), RLeg = deg(-2, 0, 6), LKnee = deg(-34), RKnee = deg(-12) }
local POUNCE = { Root = deg(-10), Waist = deg(-14), Neck = deg(30), RArm = deg(140, 0, 40), LArm = deg(140, 0, -40), RElbow = deg(20), LElbow = deg(20), LLeg = deg(40, 0, -30), RLeg = deg(20, 0, 30), LKnee = deg(-70), RKnee = deg(-50) }
local RIDE = { Root = deg(6), RootDrop = V(1), Waist = deg(-4), Neck = deg(2), LArm = deg(56, 0, 16), RArm = deg(56, 0, -16), LElbow = deg(14), RElbow = deg(14), LLeg = deg(82, 0, -24), RLeg = deg(82, 0, 24), LKnee = deg(-84), RKnee = deg(-84) }
local THROWN = { Root = deg(20), Waist = deg(20), Neck = deg(20), LArm = deg(150, 0, -56), RArm = deg(128, 0, 62), LElbow = deg(16), RElbow = deg(34), LLeg = deg(56, 0, -26), RLeg = deg(-26, 0, 28), LKnee = deg(-30), RKnee = deg(-64) }
local PARCEL = { Root = deg(6), RootDrop = V(1), Waist = deg(-6), Neck = deg(8), LArm = deg(2, 0, 2), RArm = deg(2, 0, -2), LElbow = deg(4), RElbow = deg(4), LLeg = deg(84, 0, -12), RLeg = deg(84, 0, 12), LKnee = deg(-8), RKnee = deg(-8) }
local TOP = { Waist = deg(4), Neck = deg(12), LArm = deg(4, 0, -4), RArm = deg(4, 0, 4), LLeg = deg(2, 0, 2), RLeg = deg(46, 0, 4), RKnee = deg(-92) }
local DIZZY = { Waist = deg(-4), Neck = deg(6), LArm = deg(14, 0, -74), RArm = deg(22, 0, 66), LElbow = deg(24), RElbow = deg(38), LLeg = deg(8, 0, -18), RLeg = deg(-4, 0, 16), LKnee = deg(-22), RKnee = deg(-14) }

-- which leg a part of a pet belongs to: "F", "M", "H", "1" ... from the front to the back, "" on two legs, nil = it is no leg
local function legOf(name)
	name = string.gsub(string.gsub(name, "Glow", ""), "Lamp", "")
	for _, k in { "Leg", "Shin", "Talon", "Limb", "Low" } do
		local at = string.match(name, "^" .. k .. "(%w?)[LR]$")
		if at then
			return at
		end
	end
	return nil
end

-- the box round those parts of a pet, at `k` times its size
local function around(b, shows, k)
	local lo, hi = V(1, 1, 1) * 99, V(1, 1, 1) * -99
	for name, e in b.parts do
		if shows(name) then
			lo, hi = lo:Min((e[1] - e[2]) * k), hi:Max((e[1] + e[2]) * k)
		end
	end
	return lo, hi
end

-- a pet of the box a second time, k times as large, and nothing of it to be seen but those parts
local function giant(w, p, shows, k)
	local st, rp = w.St, table.clone(p.rp)
	rp.Scale *= k
	local m = st.pvc.SpawnAerialPet(rp, w.Space, 0, { Walk = true, GroundY = w.P(0, 0, 0).Y })
	if not m then
		return nil
	end
	for _, e in m:GetDescendants() do
		if e:IsA("BasePart") then
			if not shows(e.Name) then
				e.LocalTransparencyModifier, e.CastShadow = 1, false
			end
		elseif e:IsA("Decal") then
			e.LocalTransparencyModifier = 1
		elseif e:IsA("ParticleEmitter") or e:IsA("Light") or e:IsA("Trail") or e:IsA("Beam") or e:IsA("Highlight") then
			e.Enabled = false
		end
	end
	st.pvc.SetRevealAir(m, false)
	for _, e in if m.Parent then m.Parent:GetChildren() else {} do -- the shadows of three giants would lie in each other
		if e.Name == "Blob" and e:IsA("BasePart") then
			e.Transparency = 1
		end
	end
	return m
end

-- its feet under the box, so big that the hips are in the floor. which = "F" or "H": only the front ones or only the hind ones; at = where
-- the middle of those legs is under the box. false = it has none
local function feet(w, p, which, at)
	local b, legs, pairs2 = p.b, false, false
	for name in b.parts do
		local l = legOf(name)
		legs, pairs2 = legs or l ~= nil, pairs2 or l ~= nil and l ~= ""
	end
	if not legs then
		return false
	end
	local function shows(name)
		local l = legOf(name)
		return l ~= nil and (not which or not pairs2 or (which == "F") == (l == "F" or l == "M" or l == "1"))
	end
	local lo, hi = around(b, shows, 1)
	local k = math.min(HIP / (hi.Y - lo.Y), WIDE / math.max(hi.X, -lo.X))
	local m = giant(w, p, shows, k)
	if m then
		local x = {}
		for name, e in b.parts do
			if shows(name) and (e[1].Y - e[2].Y - lo.Y) * k < 7 then -- what is lower than that has to pass the lens
				table.insert(x, { at.X + (e[1].X - e[2].X) * k, at.X + (e[1].X + e[2].X) * k })
			end
		end
		table.insert(w.feet, { m = m, x = x, at = V(at.X, -lo.Y * k, at.Z - (lo.Z + hi.Z) / 2 * k) })
	end
	return true
end

-- a pet without legs: its tail out of the back of the box, right over the floor and beside the ribbon; or what it has instead, down out of the floor. Returns how
-- far that hangs under the box
local TAILS = { { "^Tail", "^Fluke", "^Plumes" }, { "^Tentacle" }, { "^Storm" }, { "^Thruster", "^Arm", "^Fore" } } -- the first of these it has
local function tail(w, p)
	for i, list in TAILS do
		local function shows(name)
			for _, k in list do
				if string.find(name, k) then
					return true
				end
			end
			return false
		end
		local lo, hi = around(p.b, shows, 1)
		local size = hi - lo
		if size.X > 0 then
			local most = if i == 1 then V(20, 26, 34) else V(40, 13, 44)
			local k = math.min(most.X / size.X, most.Y / size.Y, most.Z / size.Z)
			local mid = (lo + hi) / 2 * k
			local m = giant(w, p, shows, k)
			if m then
				table.insert(w.feet, { m = m, x = {}, on = true, at = if i == 1 then V(12 - mid.X, 2.5 - lo.Y * k, BACK - lo.Z * k) else V(-mid.X, 1 - LOW - hi.Y * k, -mid.Z) })
			end
			return if i == 1 then 0 else size.Y * k - 1
		end
	end
	return 0
end

-- where it runs: the grass under its middle, -Z is its way; and how far it has come
local function lane(w, T)
	local K, film = w.K, w.Film
	if T < K.dive then -- out of the hills and over the lens
		return CF(0, 0, LENS1 + 26 + 90 * (K.over - T)), 90 * T
	elseif T < K.pull - 0.05 then -- away through the flowers, clear of the hill at its right
		return CF(1, 0, 4 - 74 * (T - K.dive)), 200 + 74 * (T - K.dive)
	elseif T < K.trip then -- round and round, by the real clock: the scene stands still while he pulls
		w.r0 = w.r0 or film.Real
		local far = SPEED * (film.Real - w.r0)
		return ANG(0, far / RING - 0.6, 0) * CF(RING, 0, 0), 300 + far
	end
	return CF(X0, 0, 60 - 66 * (T - K.trip)), 600 + 66 * (T - K.trip)
end

-- with no feet under it it hops: how high its middle is, how far through this hop it is (0 to 1), and which hop. The first one goes over the lens
local function hop(w, T, far)
	local K = w.K
	local from, long, high = 85.5, 108, 18
	if T >= K.pull - 0.05 then
		from, long, high = 0, 36, 6
	elseif T >= K.dive then
		from, long, high = 200, 50, 9
	end
	local n, u = math.modf((far - from) / long + 1)
	return LOW + 0.6 + w.hangs + high * 4 * u * (1 - u), u, n
end

local function runaway(w, T)
	local K = w.K
	local base, far = lane(w, T)
	if w.hangs and T < K.trip then
		local y, u, n = hop(w, T, far)
		return base * CF(0, y, 0) * ANG(0.09 * (1 - 2 * u), 0, 0.05 * (n % 2 - 0.5)), base, far
	elseif T < K.stumble then
		local a = PI * far / 15
		return base * CF(0, LIFT + 1.5 * math.abs(math.sin(a)), 0) * ANG(0.045 * math.sin(2 * a), 0, 0.03 * math.sin(a)), base, far
	end
	-- its paws are in the ribbon: it goes over them, its front edge ploughs the meadow
	local q = T - K.stumble
	local b = span(T, K.down, K.down + 0.36)
	local tip = PI / 2 * span(T, K.stumble, K.down) ^ 2.2 - 0.09 * math.sin(PI * b) * (1 - b)
	return CF(X0, 11 * (1 - smooth(q / 0.32)), 24.8 - 9.5 * (1 - math.exp(-7 * q))) * ANG(-tip, 0, 0) * CF(0, 9, 26), base, far
end

function Run.Film(w, kit)
	pack(w, kit, K2)
	local K, S, me, FX, st = w.K, w.Set, w.Me, w.FX, w.St
	Sets.Paint(S.band, w.skin[2]:Lerp(Color3.fromRGB(150, 84, 20), 0.3)) -- the ribbon he pulls off lies on it before the lens: a shade deeper than that
	w.hold, w.r0, w.feet, w.seen, w.seenAt, w.hangs = K.burst - 0.22, nil, {}, nil, nil, nil
	w.lain = runaway(w, K.down + 0.36) -- how it lies when it has fallen
	spawn(w)
	local star, B, C = w.star, w.pets[#w.pets - 1], w.pets[#w.pets - 2]
	if star then
		if not feet(w, star, B and "F", V(0, 0, if B then -15 else 0)) then
			w.hangs = tail(w, star) -- it hops: whatever the others have for feet stays inside
		elseif B and not feet(w, B, "H", V(0, 0, 15)) then
			feet(w, star, "H", V(0, 0, 15))
		end
	end
	-- it runs over the lens: that lies in the widest lane between the feet
	local gx, room = 0, -1
	for x = -21, 21 do
		local free = 7
		for _, f in w.feet do
			for _, e in f.x do
				free = math.min(free, math.max(e[1] - x, x - e[2]))
			end
		end
		if free > room then
			gx, room = x, free
		end
	end
	w.gx = gx
	-- the last picture: he at the left of the rarest, the other two at its right. Places on the stage
	local H, D, left, right = 5.4, 1.6, 3.6, 4
	if star then
		star.to = V(0, 0, 0)
		w.sit = V(-star.b.half - 3.5 - 0.15 * star.b.front, 0, 1.6)
		left, right, H, D = 3.2 - w.sit.X, star.b.half, math.max(H, star.b.tall - star.b.low), math.max(D, star.b.front)
		if B then
			B.to = V(star.b.half + B.b.half + 1.4, 0, 1)
			right = B.to.X + B.b.half
		end
		if C then
			C.to = V(right + C.b.half + 0.6, 0, 1.6)
			right = C.to.X + C.b.half
		end
	else
		w.sit = V()
	end
	for i, p in w.pets do
		p.inside = V(({ 14, -10.5, -17 })[#w.pets - i + 1], 0, 19.4)
		p.from, p.t0, p.t1 = V(math.clamp(p.to.X, -13, 19), 6, -34), K.down + 0.04 + 0.11 * (i - 1), K.up + 0.11 * (i - #w.pets)
		p.turns = if p.last then 2 else 3
	end
	w.beds = {}
	w.cap = mine(w, w.Prop("GiftBow", GONE, 0.085))
	for _, k in { "TintRib", "TintKnot" } do
		Sets.Paint(Sets.Parts(w.cap, k), w.skin[2])
	end

	local cues, shots, cue, sound, shot = book()
	local function stage(v)
		return w.Space * STAGE2 * v
	end
	ask(w, cue, UDim2.fromScale(0.8, 0.7)) -- (beside him and clear of who looks out under the lid)
	sound(0, "BedSky")
	sound(0.1, "CrowdPets", { Volume = 0.5 })
	sound(K.over - 0.1, "WhooshBig", { Volume = 0.8 })
	sound(K.dive - 0.35, "WingFlapBig")
	sound(K.dive + 0.05, "GlideWind", { Volume = 0.5 })
	cue(K.sits, { Sfx = "PillowPat", Shake = { 0.4, 0.2 } })
	cue(K.burst, { Sfx = "MoonBoing", Shake = { 1.2, 0.4 }, Do = function()
		local at = w.Space * w.box * V(0, 40, 24)
		w.Flash(w.rare:Lerp(WHITE, 0.4), 0.2)
		FX.Burst("GiftOpen", function()
			return FXKit.layers(Sets.Core(30), R.embers(24, 60), R.confetti(30, w.skin[1], w.skin[2], 70), R.twinkles(16))
		end, at, w.rare, 1 + 0.3 * w.power)
	end })
	sound(K.burst, "HitMagic", { Volume = 0.7 })
	sound(K.trip, "WhooshFast")
	cue(K.stumble, { Sfx = "HeelSkid", Shake = { 0.8, 0.4 } })
	cue(K.stumble + 0.16, { Sfx = "HitSub", Opts = { Volume = 0.63 }, Shake = { 0.9, 0.3 }, Do = function() -- the edge digs in
		local at = w.Space * V(X0, 0, 20)
		FX.Chunks({ At = at, N = 26, R = 22, Dir = V(-0.2, 1, -0.9), Spread = 0.6, Speed = 74, Size = { 0.8, 2.4 }, Near = 12, Life = 1.4, G = 80, Colors = kit.TURF })
		FX.Dust({ At = at, N = 16, R = 24, Out = 30, S0 = 4, S1 = 14, Life = 1.1, Color = kit.DUST, Alpha = 0.45, Clear = V(0, 0, -1) })
	end })
	cue(K.down, { Sfx = "HitCrater", Shake = { 1.8, 0.7 }, Do = function()
		local at, k = w.Space * V(X0, 2, -28), w.power
		FX.Dust({ At = at, N = 24, R = 24, Out = 44, S0 = 5, S1 = 16, Life = 1.3, Color = kit.DUST, Alpha = 0.45, Rise = 4, Clear = V(0, 0, -1) })
		FX.Burst("GiftSpill", function()
			return FXKit.layers(Sets.Core(50), R.confetti(40, w.skin[1], w.skin[2], 90), R.twinkles(20), Sets.Flutter(TX.petal, 22, 1.2, 40, kit.PETAL))
		end, at + V(0, 20, 6), w.rare, 1 + 0.35 * k)
		FX.Chunks({ At = at + V(0, 14, 0), N = 26 + math.floor(26 * k), R = 14, Dir = V(0, 0.5, -1), Spread = 0.7, Speed = 90 + 40 * k, Size = { 1, 2.4 }, Near = 16, Life = 1.2, G = 70, Drag = 0.8, Colors = { w.skin[1], w.skin[2], WHITE, w.rare } })
		if kit.COIN and w.cash then
			FX.Burst("GiftCoins", coins(kit.COIN), at + V(0, 16, 0), nil, 0.4 + k)
		end
	end })
	sound(K.down, "HitBoom", { Volume = 0.5 }) -- (the crater is the blow: two whole ones cover the music)
	sound(K.down, "ChoirHit", { Volume = 0.8 })
	for i, p in w.pets do
		sound(p.t0 + 0.1, "PetYelp", { Volume = 0.45, Pitch = 1 + 0.1 * i })
		cue(p.t1, { Keep = true, Do = function()
			if p.m then
				st.pvc.SetRevealAir(p.m, false)
			end
		end })
		cue(p.t1, { Sfx = "BodyThud", Opts = { Volume = 0.6, Pitch = if p.last then 0.8 else 1.1 }, Shake = { if p.last then 0.6 else 0.25, 0.2 }, Do = function()
			if p.m then
				st.pvc.SetRevealPose(p.m, "hop")
			end
			FX.Dust({ At = stage(p.to + V(0, 0.5, 0)), N = 10, R = p.b.half, Out = 16, S0 = 1.2, S1 = 4, Life = 0.8, Color = kit.DUST, Alpha = 0.5 })
			FX.Burst("GiftPet", function()
				return FXKit.layers(R.embers(16, 30), R.twinkles(8))
			end, stage(p.to + V(0, 0.5 * p.b.tall, 0)), p.color, if p.last then 1 else 0.5)
		end })
	end
	cue(K.lands, { Sfx = "BodyThud", Shake = { 0.5, 0.25 }, Do = function()
		FX.Dust({ At = stage(w.sit + V(0, 0.4, 0)), N = 12, R = 1.2, Out = 18, S0 = 1, S1 = 3.6, Life = 0.8, Color = kit.DUST, Alpha = 0.5 })
	end })
	sound(K.bow, "PillowPat", { Pitch = 1.4 })
	local named, length, settle = tell(w, cue, function()
		return stage(V((right - left) / 2, 2, -9)) -- (behind them)
	end)
	w.named0, w.free = named, named + 0.86 -- the rarest pulls the ribbon off him
	sound(named + 0.02, "RibbonUnwrap")
	sound(named + 0.1, "WhooshBy", { Pitch = 1.3, Volume = 0.6 })
	sound(w.free, "DizzyStars", { Volume = 0.7 })
	cue(w.free - 0.06, { Sfx = "WingFlap", Do = function()
		me:Flap(0.6)
	end })
	if star then
		sound(named - 0.5, "PetGreet", { Volume = 0.6 })
	end

	-- 1: in the grass; it thunders over the lens, and behind it comes he
	shot(0, { Cam = { V(gx, 1.5, LENS1 + 1), V(gx, 1.9, LENS1 - 1) }, Look = function(film)
		local T = w.Film.T
		local u = smooth(span(T, K.over - 0.05, K.over + 0.45))
		return w.P(0, 24, LENS1 + 70):Lerp(me.Head.Position, u)
	end, Mm = 19, Hand = 0.8, Grade = { Tint = Color3.fromRGB(255, 250, 240), Contrast = 0.1, Saturation = 0.12, In = 0.1 } })
	-- 2: after it, low over the flowers: it gallops away, he shoots past the lens and up to its lid, and is as small as a fly
	shot(K.dive, { Pace = 1.25, Cam = function()
		local u = span(w.Film.T, K.dive, K.pull)
		return w.Space * (lane(w, w.Film.T) * V(-10 + 16 * u, 10 - 3 * u, 112 - 8 * u))
	end, Look = function()
		return w.Space * (lane(w, w.Film.T) * V(0, if w.hangs then 34 + w.hangs else 41, 26))
	end, Mm = 20, Hand = 0.6, Ease = "Linear" })
	-- 3: behind its lid, as fast as it: he sits the wrong way round on the rim. The further the ribbon is off, the further back the lens:
	-- and there is somebody under him
	local function behind(a, b)
		return function()
			local g = w.tug
			local now = w.Film.Real -- asked twice a frame: for the place and for the aim
		w.seen = (w.seen or 0) + (smooth(g.far) - (w.seen or 0)) * (1 - math.exp(-7.5 * math.max(now - (w.seenAt or now), 0)))
		w.seenAt = now
			local u = w.seen
			local base, far = lane(w, w.Film.T)
			return w.Space * (base * (a:Lerp(b, u) + V(0, (if w.hangs then hop(w, w.Film.T, far) else LIFT) + 44 + 52 * math.sin(AJAR * (1 + u)), SEAT.Z)))
		end
	end
	shot(K.pull - 0.05, { Cam = behind(V(0.8, 2.8, 9.5), V(4.6, 0.6, 15.5)), Look = behind(V(1.6, 2.2, 0), V(4.4, -0.9, 0)), Mm = 18, Hand = 0.4 }) -- (from twice as far he was a dot over a pillar of gold)
	-- 4: it comes at the lens, trips and falls on its face; he whirls past
	shot(K.trip, { Cam = { V(-35, 2.4, -50), V(-31, 3.4, -53) }, Look = { V(6, 40, 40), V(14, 22, 0), V(10, 14, -20) }, Mm = 19, Hand = 0.6, Ease = "Linear" })
	-- 5: the mouth of the box, and who comes out of it
	local size = workspace.CurrentCamera.ViewportSize
	local mm = 21
	local wide = 12 / mm * size.X / math.max(size.Y, 1) -- half a picture's width, one stud before the lens
	local mid, whole = (right - left) / 2, right + left
	local near, aim = Sets.Frame({ Eye = 2.2, Mm = mm, Top = H, Front = D, Near = 3.4, FeetAt = 0.87, TopAt = 0.2, From = math.max(9, whole / (1.04 * wide) + 1) })
	local off = mid + 0.16 * wide * near -- they are in the left of it: the right belongs to the word
	local beside = 6 * math.max(wide, 1.1) + 3 -- clear of the way of the lens on a narrow screen too
	shot(K.cut, { Cam = { STAGE2 * V(off + 3, 2.6, near + 3), STAGE2 * V(off, 2.2, near) }, Look = STAGE2 * V(mid + 0.25 * wide * near, aim, 0), Mm = mm, Hand = 0.25, Ease = "Out" })
	for i, b in { { math.max(off + 0.85 * wide * near, right + 9), -3, 0.3 }, { off - beside, near - 6, 2.9 }, { off + beside, near - 6, 3.4 }, { off + 1.05 * wide * near, -9, -0.2 } } do -- grass and flowers beside them and beside the last lens
		w.beds[i] = STAGE2 * CF(b[1], 0, b[2]) * ANG(0, b[3], 0)
	end

	w.acts = { { 0, "reachOut", CHASE, 0.01 }, { K.dive + 0.02, "leap", POUNCE, 0.12 }, { K.sits - 0.1, "fallBrace", RIDE, 0.12 }, { K.burst, "flail", THROWN, 0.1 }, { K.cut, "gasp", PARCEL, 0.01 },
		{ named - 0.02, "gasp", TOP, 0.16 }, { w.free, "gasp", DIZZY, 0.2 } }
	local track = {}
	for _, a in w.acts do
		table.insert(track, { a[1], a[2], a[4] })
	end
	local look, start = weather(w)
	return { Length = length, Settle = settle, Track = track, Shots = shots, Cues = cues, Slow = { { At = K.stumble + 0.36, Speed = 0.25, For = 0.4, In = 0.06, Out = 0.12 } }, Look = look, Start = start }
end

function Run.Step(w, film, dt)
	local K, S, me, st, FX, g = w.K, w.Set, w.Me, w.St, w.FX, w.tug
	local T = haul(w, film, function(power) -- the ribbon comes up a bit further, the lid jumps, and he with it
		g.up = (9 + 9 * g.k) * power
		local at = w.Space * w.box * V(math.random(-12, 14), 38 + 20 * g.open, 26)
		FX.Chunks({ At = at, N = 2 + math.floor(3 * g.k), R = 2, Dir = V(0, 0.8, 0) + (w.Space * w.box).ZVector * 0.8, Spread = 0.8, Speed = 30, Size = { 0.4, 1 }, Near = 10, Life = 0.7, Colors = { WHITE, w.skin[2], w.rare }, Glow = true })
		me:Flap(0.4 + 0.4 * power)
	end)
	local now = film.Real
	local box, base, far = runaway(w, T)
	w.box = box
	w.Show(S.low, true)
	w.Show(S.decks, false)
	w.Show(S.deck, false)
	w.Show(S.sea, false) -- under the meadow, which hides it

	-- the lid: it jumps with every pull; then it is a catapult
	local loose = smooth(span(T, K.pull - 0.05, K.pull + 0.1))
	if T < K.burst then
		g.open = loose * AJAR * (1 + g.far) + 0.045 * g.jerk + 0.1 * span(T, w.hold, K.burst) ^ 2
	end
	local fly = T - K.trip
	local lid = if fly < 0 then lidOf(box, g.open + 2 * span(T, K.burst, K.trip) ^ 2)
		else CF(X0 + 10 + 46 * fly, 96 + 46 * fly - 70 * fly * fly, 66 - 30 * fly) * ANG(2.2 + 3 * fly, 1.1 * fly, 0.9 * fly)
	put(w, box, if T >= K.cut then GONE else lid)
	local gap = if T < K.burst then 52 * math.sin(g.open) - 4 else 30

	-- the feet
	local steps = if w.hangs and T < K.trip then select(3, hop(w, T, far)) else math.floor(far / 15)
	if steps ~= w.steps and T < K.stumble then
		w.steps = steps
		if T > 0.1 then
			w.Sfx("PawStep", { Volume = if T < K.dive then 1 else 0.55, Pitch = 0.94 + 0.12 * (steps % 2) })
			w.Shake(if T < K.dive then 0.7 else 0.25, 0.16)
			if T < K.pull - 0.05 then
				FX.Dust({ At = w.Space * (base * V(0, 1, 0)), N = 6, R = 16, Out = 18, S0 = 3, S1 = 7, Life = 0.7, Color = w.kit.DUST, Alpha = 0.6 })
			end
			if g.hop == 0 and T >= K.sits then
				g.up = math.max(g.up, 6)
			end
		end
	end
	for _, f in w.feet do
		if T < K.cut then
			st.pvc.MoveRevealPet(f.m, w.Space * (if f.on then box elseif T < K.stumble then base else box * CF(0, -LIFT, 0)) * CF(f.at), true)
			st.pvc.SetRevealGait(f.m, far, not f.on)
		elseif not f.gone then
			f.gone = true
			st.pvc.MoveRevealPet(f.m, w.Space * GONE, true)
		end
	end

	-- the pets: their faces in the gap under him; tossed about in the fall; out of the mouth head over heels
	local tip = span(T, K.stumble, K.down)
	for i, p in w.pets do
		if p.m then
			local cf
			if T < K.pull - 0.1 then
				cf = GONE -- the lid is shut: nothing of them to be seen, nothing to be drawn
			elseif T < p.t0 then
				local peep = if gap > 0.6 then 0.5 * math.min(gap, 9) - 1.4 + 0.3 * math.sin(now * 3 + i) * loose else -4
				cf = CF(p.inside.X, 36 + peep - p.b.eye.Y, p.inside.Z - p.b.front) * ANG(0, PI, 0)
				if tip > 0 then -- inside it they slide to where they will roll from
					cf = cf:Lerp(w.lain:Inverse() * STAGE2 * rolling(p, p.from, PI, 0), smooth(tip * 1.6))
				end
				cf = box * cf
			else
				local u = 1 - (1 - span(T, p.t0, p.t1)) ^ 1.6
				local at = p.from:Lerp(p.to, u)
				local out = smooth(span(at.Z, -15.5, -9)) -- over the edge of the box, 6 studs down to the grass
				cf = STAGE2 * rolling(p, V(at.X, 6 * (1 - out) + 5 * math.sin(PI * u) * out, at.Z), PI, 2 * PI * p.turns * u)
				if p.last then
					local see, off = smooth(span(T, p.t1 + 0.2, p.t1 + 0.5)), smooth(span(T, w.named0 - 0.05, w.free))
					local turn = PI - rad(38) * see
					local back = 2.2 * off
					cf = if T < p.t1 then cf else STAGE2 * CF(p.to) * ANG(0, turn, 0) * CF(0, -p.b.low, back)
					st.pvc.SetRevealGait(p.m, back, off > 0 and off < 1)
					p.turned = turn
				end
			end
			p.cf = cf
			st.pvc.MoveRevealPet(p.m, w.Space * cf, true)
		end
	end

	if (T >= K.cut) ~= (w.grown == true) then
		w.grown = T >= K.cut
		for i, m in S.tufts do
			m.Parent = if w.grown then w.Folder else nil
		end
	end
	if w.grown then
		for i, m in S.tufts do
			m:PivotTo(w.Space * w.beds[i] * ANG(0.035 * math.sin(T * 1.9 + i * 2), 0, 0.045 * math.sin(T * 1.4 + i)))
		end
	end

	-- the light: at the lens side of the box, in the gap, and in its mouth
	local lit = T >= K.stumble + 0.2
	S.glow.Color = if T < K.dive then LAMP else LAMP:Lerp(w.rare, 0.25)
	S.glow.Parent.Position = w.Space * (if lit then STAGE2 * V(-4, 16, -10) elseif T < K.dive then base * V(0, 6, 34) else box * V(4, 40 + 0.5 * gap, 27))
	S.glow.Brightness = if lit then 0.9 elseif T < K.dive then 0.6 elseif T >= K.pull - 0.05 then 0.3 + 0.7 * g.far + 0.5 * g.jerk else 0
	for i, b in S.leaks do
		b.Enabled = loose > 0 and T < K.burst + 0.1 and gap > 0.4 and i % 2 == 0
		if b.Enabled then
			local x = (i - 4) / 2
			local from = box * V(20 * x + 2, 36 + 0.5 * gap, 22)
			b.Attachment0.Position, b.Attachment1.Position = from, from + box:VectorToWorldSpace(V(0.8 * x + 0.1 * math.sin(now * 2 + i), 0.35, 1)) * (18 + 16 * g.far)
			b.Width0, b.Width1 = 0.5 * gap, 4 + 7 * g.far
		end
	end

	-- him
	local x = w.extra
	table.clear(x)
	me.Extra = x
	me.Look, me.Grounded = nil, T >= K.lands
	w.kit.own(me, x, w.acts, T)
	local function add(j, v)
		x[j] = (x[j] or V()) + v * rad(1)
	end
	local bend = nil
	if T < K.dive then
		local at = base * V(w.gx + 0.8 * math.sin(4 * T), 6.4 + 0.5 * math.sin(6 * T), 41 - 1.6 * math.sin(7 * T))
		me:FlyAt(w.Space * at, w.Space:VectorToWorldSpace(V(0.03 * math.cos(4 * T), 0, -1)), 0.14 * math.sin(4 * T), 72)
		add("RElbow", deg(22 + 22 * math.sin(16 * T))) -- it slips away between his fingers
		add("LArm", deg(26 * math.sin(11 * T)))
		add("LLeg", deg(16 * math.sin(15 * T)))
		add("RLeg", deg(-16 * math.sin(15 * T)))
	elseif T < K.sits then
		local u = span(T, K.dive, K.sits)
		local seat = lid * CF(SEAT) * ANG(0, PI, 0)
		local at = (base * V(-6, 9, 104)):Lerp(seat.Position, u ^ 0.85) + V(0, 30 * u * (1 - u), 0)
		local air = CF(at) * base.Rotation * ANG(0, PI * smooth(span(u, 0.35, 1)), 0) * CF(0, 3 * u, 0) * ANG(-1.1 * (1 - u) - 2 * PI * smooth(span(u, 0.3, 0.95)), 0, 0) * CF(0, -3 * u, 0)
		me.Feet = w.Space * air
	elseif T < K.trip then
		me.Feet = w.Space * lid * CF(SEAT + V(0, 0.55 * g.hop, 0)) * ANG(0, PI, 0)
		local j, k, out = g.jerk, g.far, smooth(span(T, w.hold, w.hold + 0.1)) -- both fists to the chest and back over he goes
		local h = math.min(g.hop, 3)
		add("Waist", deg(4 + 26 * j - 6 * k + 16 * out, 0, 4 * math.sin(now * 5)))
		add("Neck", deg(-10 * j + 4 * math.sin(now * 9), 0, 5 * math.sin(now * 5 + 1)))
		add("LArm", deg(-34 * j + 96 * out, 0, -16 * j))
		add("RArm", deg(-34 * j + 96 * out, 0, 16 * j))
		add("LElbow", deg(96 * j - 10 * out))
		add("RElbow", deg(96 * j - 10 * out))
		add("LLeg", deg(-7 * h + 10 * j, 0, -6 * h))
		add("RLeg", deg(-7 * h + 10 * j, 0, 6 * h))
		add("LKnee", deg(12 * h + 40 * j))
		add("RKnee", deg(12 * h + 40 * j))
		bend = { -14, 50, -24, 36 }
	elseif T < K.cut then
		local u = span(T, K.trip, K.cut)
		local at = V(14, 100, 44) * (1 - u) ^ 2 + V(-13, 7.5, -17) * (2 * u * (1 - u)) + V(-36, 5, -58) * u * u
		me.Feet = w.Space * CF(at) * ANG(0, 0.6, 0) * ANG(-7 * u, 2.4 * u, 0.8 * math.sin(5 * u)) * CF(0, -3, 0)
		local k = 22 * math.sin(20 * T)
		add("LLeg", deg(k))
		add("RLeg", deg(-k))
		add("LArm", deg(-k))
	else
		local u, spin = span(T, K.lands - 0.3, K.lands), span(T, w.named0, w.free)
		local slide = 1 - (1 - span(T, K.lands, K.lands + 0.4)) ^ 2
		local at = w.sit + V(-7 * (1 - u) - 1.4 * (1 - slide), 13 * (1 - u * u), 3 * (1 - u))
		local turn = 2 * PI * (1 - (1 - span(T, K.lands - 0.3, K.lands + 0.45)) ^ 2) + 6 * PI * (1 - (1 - spin) ^ 1.6)
		me.Feet = w.Space * STAGE2 * CF(at) * ANG(0, PI + 0.3 + turn, 0)
		local plop = math.sin(PI * span(T, K.bow, K.bow + 0.22))
		add("Neck", deg(-16 * plop))
		if spin <= 0 and T > K.bow + 0.3 then -- he blows at it, he wriggles: tied up he is
			local a = math.sin(now * 13)
			add("Waist", deg(0, 9 * a, 5 * a))
			add("Neck", deg(10, -14 * a, 0))
			add("LLeg", deg(5 * math.sin(now * 17)))
			add("RLeg", deg(-5 * math.sin(now * 17)))
		elseif spin >= 1 then
			local a = now * 3.6
			add("Root", deg(5 * math.cos(a), 0, 7 * math.sin(a)))
			add("Waist", deg(5 * math.sin(a), 0, 5 * math.cos(a)))
			add("Neck", deg(8 * math.cos(a + 1), 0, 16 * math.sin(a + 1)))
			add("LArm", deg(0, 0, 14 * math.sin(a)))
			add("RArm", deg(0, 0, 14 * math.sin(a)))
		end
		bend = { -14, 58, -24, 44 }
	end
	me:Mode(if T < K.sits then "fly" elseif T >= K.trip and T < K.lands then "shake" else "idle")
	me:Bend(bend, bend)
	me:ShowWings(T < K.cut or T >= w.free - 0.06) -- they are wrapped up with him, and hide nobody while he spins
end

-- the ribbons end in his hands and round his chest: when he stands as he will be seen
function Run.Late(w, film)
	local K, S, me, T, now, g = w.K, w.Set, w.Me, film.T, film.Real, w.tug
	local back = w.Space:Inverse()
	local box = w.box
	if not box then
		return
	end
	local lid = lidOf(box, g.open)
	local hand = back * me.Hand.Position
	local fist = back * (me.Model:FindFirstChild("LeftHand") or me.Model:FindFirstChild("Left Arm") or me.Hand).Position
	local wind = box:VectorToWorldSpace(V(0, 0, 1))
	if T < K.trip then
		local rides = T >= K.pull - 0.05
		ribbons(w, { true, not rides, not rides, false })
		for j = 2, if rides then 1 else 3 do -- from the bow over the edge and out into the wind
			local side = if j == 2 then -1 else 1
			local from, over = lid * V(3.4 * side, 10.6, 6.2), lid * V(15 * side, 9.2, 27.8) -- out of the knot and over the edge between its loops
			local tail = blown(over, box:VectorToWorldSpace(V(7 * side, 4, 14)), now, 2.4)
			lay(w, j, function(s)
				return if s < 0.34 then from:Lerp(over, s / 0.34) + V(0, 1.2 * math.sin(PI * s / 0.34), 0) else tail((s - 0.34) / 0.66)
			end, 5, box:VectorToWorldSpace(V(1, 0, 0)), function(s)
				return 0.8 * math.sin(5 * s - 8 * now + j) * s
			end)
		end
		if T < K.pull - 0.05 then -- the one he is after: down over the back, and its end always a hand before his own
			local top = box * V(0.6 * w.gx, 31, 28.1)
			local tip = if T < K.dive then hand + wind * -(1.6 + 0.9 * math.sin(7 * T)) + V(0, 0.5 * math.sin(19 * T), 0) else box * V(0, -4, 44)
			local low = box * V(0.8 * w.gx, 1, 31)
			lay(w, 1, function(s)
				return top * (1 - s) ^ 2 + low * (2 * s * (1 - s)) + tip * s * s + V(1.4 * math.sin(9 * s - 14 * now) * s * (1 - s) * 2, 0, 0)
			end, function(s)
				return 6.4 - 4 * s
			end, box:VectorToWorldSpace(V(1, 0, 0)), nil)
		else -- up out of the band on the wall into his fists, and what he has pulled off already flies out behind them
			local up = V(0, 0.7 * g.jerk, 0) -- each pull takes it a bit further off the band
			local way = { box * V(-2.5, 25, 26.4), lid * V(-2.5, -4.4, 28.5), lid * (V(-2.5, 1.6, 28.4) + up), lid * (V(-2.5, 7.4, 28.7) + up), fist, hand }
			local long = 5 + 26 * g.far + 4 * g.jerk
			local tail = blown(hand, box:VectorToWorldSpace(V(-1, -0.34 + 0.4 * g.jerk, 0.5)) * long, now, 1.6)
			local wide = { 4.4, 4.4, 4, 2, 0.8, 0.8, 2.4, 3.6, 4 } -- broad on the band, gathered in his fists, broad again where it flies
			lay(w, 1, function(s)
				local i = math.round(s * S.spans)
				return if i <= 5 then way[i + 1] else tail((i - 5) / 3)
			end, function(s)
				return wide[math.round(s * S.spans) + 1]
			end, box:VectorToWorldSpace(V(1, 0, 0)), function(s)
				return math.max(0, s - 5 / 8) * 2.6 * math.sin(4 * s - 6 * now)
			end)
			w.kit.pleats(w, 2, S.strands[1].ends[5].CFrame)
			w.kit.pleats(w, 1, S.strands[1].ends[6].CFrame)
		end
		return
	end
	w.kit.pleats(w, 1)
	w.kit.pleats(w, 2)
	-- round him: twelve quarters of a turn from his hips to his shoulders, wide loops in the air, tight when he lands
	local chest = back * me.Torso.CFrame
	local off = span(T, w.named0, w.free)
	local loops = 1 + 2.4 * (1 - smooth(span(T, K.trip + 0.2, K.lands))) + 0.3 * off
	local star = w.star
	local bite = star and star.cf and star.p ~= 0 and T >= star.t1 + 0.35
	local nose = if bite then star.cf * star.b.nose else nil
	ribbons(w, { off < 1, off < 0.5, bite or T < K.cut, off > 0 })
	local function round(s) -- s = 0..1 from the hips up
		local a = 6 * PI * s
		return chest * V(1.95 * loops * math.sin(a), -1.25 + 2 * s + (loops - 1) * (s - 0.4) * 2, -1.12 * loops * math.cos(a))
	end
	local up = chest:VectorToWorldSpace(V(0, 1, 0))
	for j = 1, 2 do
		lay(w, j, function(s)
			return round((j - 1 + s) / 2)
		end, 0.78, up, nil, 0.39)
	end
	if nose then -- the loose end is in its mouth
		local from = round(0.5)
		local sag = 1.2 * (1 - smooth(span(T, w.named0 - 0.1, w.named0)))
		lay(w, 3, function(s)
			return from:Lerp(nose, s) - V(0, sag * math.sin(PI * s), 0)
		end, 0.8, V(0, 1, 0), function(s)
			return 0.5 * math.sin(3 * s + 2 * now)
		end)
		if off > 0 then -- and what has come off him, on the grass before it
			local a = nose - V(0, 0.2, 0)
			local way = STAGE2:VectorToWorldSpace(V(-0.4, 0, 1))
			local long = 5 * smooth(off)
			lay(w, 4, function(s)
				local y = a.Y * (1 - smooth(s * 2.4)) + 0.12
				return V(a.X, 0, a.Z) + V(0, y, 0) + way * (0.4 + long * s) + STAGE2:VectorToWorldSpace(V(1.3 * math.sin(8 * s), 0, 0)) * s
			end, 0.8, V(1, 0, 0), nil)
		end
	elseif T < K.cut then -- the end of it flies behind him
		lay(w, 3, blown(chest.Position, V(6, 12, 9), now, 2), 1.2, V(1, 0, 0), nil)
	end
	-- the bow on his head
	local fall = 1 - span(T, K.bow - 0.22, K.bow)
	local plop = math.sin(PI * span(T, K.bow, K.bow + 0.2))
	w.cap:PivotTo(if T < K.bow - 0.22 then w.Space * GONE else me.Head.CFrame * CF(0, 0.95 + 9 * fall * fall - 0.15 * plop, 0.1) * ANG(0, 0.25, 0.1))
end

------------------------------------------------------------------------------------------------------------ 3: the balloons

local Float = { Clean = clean }
local K3 = { grab = 1.5, pull = 1.95, burst = 2.5, sits = 3, slam = 3.62, eyes = 3.76, rise = 4.36, stand = 4.72, word = 4.95, won = 5.3, named = 6.3, Length = 8 }
local WAY3 = ANG(0, rad(100), 0) -- it plays in a frame of its own, +Z to the lens: that looks over the meadow at the cliffs
local HIGH, FALLS = 262, V(0, 0, -30) -- how high it hangs when the film begins, and over which place
local GRIP = V(-1.5, 80, 7) -- where he holds the ribbon, from the middle of the box
local OVER, PAST = V(8, 23, 17), V(3.4, -4, -6) -- the lens and its aim at the end of the pull, from his middle: past him, down at the isle
-- the bunch, from the middle of the box: at both sides of him, behind him, over him. They go in the order of BANG, three stay
local BUNCH = { V(-10, 84, 0), V(-4.5, 88.5, -6), V(5.5, 87.5, -6), V(11, 83.5, -1), V(-8.5, 75.5, -7), V(8.5, 75, -7), V(0.5, 79, -9), V(-7.5, 94.5, 2), V(1.5, 97, -2), V(9, 94, 2), V(-13, 92.5, 7), V(14, 92, 7), V(-3, 104.5, -3), V(5.5, 105, -3), V(1, 111, 1) }
local BANG = { 4, 11, 5, 12, 1, 6, 10, 2, 7, 8, 3, 9 }
-- how far each cord swings out on its way down: round the balloons under it, and never between him and the lens (reckoned out beforehand)
local ROUND = { V(-6, 0, -2), V(3.9, 0, 1), V(-4, 0, 0), V(6, 0, -2), V(-6, 0, -3), V(6, 0, -3), V(5, 0, -4), V(13, 0, 0), V(4, 0, 0), V(-10, 0, 0), V(-7, 0, -3), V(7, 0, -3), V(-3.5, 0, 3.5), V(3.5, 0, 2), V(-6.9, 0, 4) }
-- a shine in three steps, each let into the face of the blocks it lies on: size, place
local SHINE = { { V(1, 2, 0.3), V(-1.5, 2, 3.95), 0.8 }, { V(1, 1, 0.3), V(-1.5, 3.5, 2.95), 0.9 }, { V(1, 1, 0.3), V(-2.5, 2.5, 2.95), 0.6 } }
local TIE = V(0, 51.5, 0) -- where all cords are tied: the knot of its bow

-- a cord from its balloon's knot to TIE, both in the bunch's space: it leaves the knot downwards, and the bow takes the rest
local function cord(b, knot)
	local long = (knot - TIE).Magnitude
	local out, into = V(0, -0.33 * long, 0) + b.round, V(0, -0.3 * long, 0) - 0.6 * b.round
	local a, z = b.cord.Attachment0, b.cord.Attachment1
	a.CFrame, z.CFrame = CFrame.lookAlong(knot, out, V(1, 0, 0)) * ANG(0, PI / 2, 0), CFrame.lookAlong(TIE, into, V(1, 0, 0)) * ANG(0, PI / 2, 0)
	b.cord.CurveSize0, b.cord.CurveSize1 = out.Magnitude, into.Magnitude
end

local HANG = { Waist = deg(4), Neck = deg(8), LArm = deg(172, 0, 4), RArm = deg(172, 0, -4), LElbow = deg(6), RElbow = deg(6), LLeg = deg(-6, 0, -8), RLeg = deg(6, 0, 8), LKnee = deg(-16), RKnee = deg(-26) }
local TUMBLES = { Root = deg(-20), Waist = deg(-24), LArm = deg(120, 0, -60), RArm = deg(150, 0, 48), LElbow = deg(30), RElbow = deg(14), LLeg = deg(70, 0, -20), RLeg = deg(10, 0, 26), LKnee = deg(-80), RKnee = deg(-40) }
local SITS = { Root = deg(12), RootDrop = V(1), Waist = deg(-2), Neck = deg(6), LArm = deg(-40, 0, -26), RArm = deg(-40, 0, 26), LElbow = deg(6), RElbow = deg(6), LLeg = deg(80, 0, -20), RLeg = deg(80, 0, 20), LKnee = deg(-14), RKnee = deg(-20) }
local DUCKS = { Root = deg(-6), RootDrop = V(1), Waist = deg(-34), Neck = deg(-26), LArm = deg(150, 0, 18), RArm = deg(150, 0, -18), LElbow = deg(112), RElbow = deg(112), LLeg = deg(112, 0, -8), RLeg = deg(112, 0, 8), LKnee = deg(-112), RKnee = deg(-112) }
local PEEPS = { Root = deg(-2), RootDrop = V(1), Waist = deg(-12), Neck = deg(8), LArm = deg(70, 0, 12), RArm = deg(70, 0, -12), LElbow = deg(100), RElbow = deg(100), LLeg = deg(108, 0, -8), RLeg = deg(108, 0, 8), LKnee = deg(-108), RKnee = deg(-108) }
local HOLDS = { Waist = deg(8), Neck = deg(-6), RootDrop = V(0.2), LArm = deg(168, 0, -20), RArm = deg(168, 0, 20), LElbow = deg(16), RElbow = deg(16), LLeg = deg(30, 0, -22), RLeg = deg(-6, 0, 22), LKnee = deg(-46), RKnee = deg(-20) }
local SHEEPISH = { Waist = deg(-4, 0, -4), Neck = deg(-4, 12, 10), LArm = deg(6, 0, -8), LElbow = deg(14), RArm = deg(142, 0, 44), RElbow = deg(132), LLeg = deg(2, 0, -7), RLeg = deg(-2, 0, 9), LKnee = deg(-4), RKnee = deg(-8) }

-- how high it hangs. The lens asks first and the set after it, so it is reckoned once a frame
local function height(w)
	local film, K, g = w.Film, w.K, w.tug
	if w.tick ~= film.Real then
		w.tick = film.Real
		local T, from = film.T, HIGH + 14 * K.pull
		w.y = if T < K.pull then HIGH + 14 * T elseif w.y1 then w.y1 + (9 - w.y1) * span(T, w.hold, K.burst) else from + (46 - from) * g.far ^ 1.5
	end
	return w.y
end

-- the box in the frame of this film: it hangs and sways, hits the meadow, goes over in the air and comes down with its open side on him;
-- then its front edge is lifted by rim studs
local function boxAt(w, T)
	local K, now = w.K, w.Film.Real
	if T < K.burst then
		local g = w.tug
		return CF(FALLS + V(0, height(w), 0)) * ANG(0.05 * math.sin(1.7 * now), 0.1 * math.sin(0.6 * now), 0.05 * math.sin(1.3 * now + 1) + 0.05 * g.jerk * g.side)
	elseif T < K.slam then
		local u = span(T, K.burst + 0.2, K.slam)
		local q = span(T, K.burst, K.burst + 0.2)
		return CF(FALLS:Lerp(w.over, u) + V(0, 9 + 27 * u + 250 * u * (1 - u) - 1.6 * math.sin(PI * q), 0)) * ANG(PI * smooth(span(u, 0.04, 0.88)) - 0.07 * math.sin(PI * q), 0, 0)
	end
	local up = span(T, K.rise, K.stand)
	local lift = w.rim * (smooth(up) + 0.16 * math.sin(PI * up) * up) + 0.02 * w.rim * (1 + math.sin(5.2 * T)) * smooth(span(T, K.stand, K.stand + 0.3))
	return CF(w.over + V(0, 0, -26)) * ANG(-math.asin(math.clamp(lift / 49, 0, 0.5)), 0, 0) * CF(0, 36, 26) * ANG(PI, 0, 0)
end

-- his way down from the ribbon to the grass
local function dropAt(w, T)
	local K = w.K
	local u = span(T, K.burst, K.sits)
	local from = FALLS + V(0, 9, 0) + GRIP - V(0, 4, 0)
	return from:Lerp(w.sit + V(0, 3, 0), u) + V(0, 44 * u * (1 - u), 0), u
end

-- the one take: over the balloons, beside him, over him while they sink, down with him into the grass, in the dark before his face, and
-- backwards out under the rim before him
local function lens(w)
	local K, T, g = w.K, w.Film.T, w.tug
	if T < K.burst then
		local a, c = smooth(span(T, 0.15, K.pull - 0.15)), smooth(g.far)
		local at = V(-34, 180, 44):Lerp(V(2, 80, 26), a) + V(0, 0, 26 * math.sin(PI * a))
		local look = V(0, 62, -6):Lerp(V(3.6, 75.5, 0), a)
		at, look = at:Lerp(GRIP - V(0, 4, 0) + OVER, c), look:Lerp(GRIP - V(0, 4, 0) + PAST, c)
		local base = FALLS + V(0, height(w), 0)
		return base + at, base + look
	end
	local him, f = dropAt(w, T)
	local low = w.sit + V(-1.6, 1.7, 8.8) -- a little to his left: the rarest passes at his right
	if T < K.sits then
		local u = smooth(f)
		return him + OVER:Lerp(low - w.sit - V(0, 3, 0), u), him + PAST:Lerp(V(0, -0.2, 0), u)
	end
	local up = smooth(span(T, K.sits + 0.06, K.sits + 0.34)) * (1 - smooth(span(T, K.slam - 0.06, K.slam + 0.16)))
	local out, side = smooth(span(T, K.rise + 0.05, K.stand + 0.3)), smooth(span(T, K.stand - 0.1, K.word + 0.2))
	local at = low:Lerp(V(low.X, w.near[1].Y, w.near[1].Z), out)
	return V(at.X + (w.near[1].X - at.X) * side, at.Y, at.Z), (w.sit + V(0, 2.6 + 3.5 * up, 0)):Lerp(w.near[2], smooth(span(T, K.rise + 0.1, K.word + 0.1)))
end

function Float.Film(w, kit)
	pack(w, kit, K3)
	local K, S, me, FX, st = w.K, w.Set, w.Me, w.FX, w.St
	w.hold, w.y, w.y1, w.tick, w.bangs = K.burst - 0.24, HIGH, nil, nil, 0
	spawn(w)
	-- the last picture: he and the rarest under the front edge of the box, the next one at his left, the third at its right
	local star, B, C = w.star, w.pets[#w.pets - 1], w.pets[#w.pets - 2]
	local half = if star then star.b.half else 2
	w.rim = if star then math.clamp(star.b.tall - star.b.low, 5.4, 11) else 8
	local EDGE, x0 = 57, -half - 3.4 - (if star then 0.24 * star.b.front else 0) -- room for its turn
	local left, right = x0 - 2.8, half + (if star then 0.24 * star.b.back else 0)
	if B then
		left = x0 - 2.7 - 2 * B.b.half
	end
	if C then
		right += 0.8 + 2 * C.b.half
	end
	local push = math.min(0, right - 6.4 - half) -- in the dark they all stand so much further left: the wall is there
	w.sit, w.holds, w.carries = V(x0 + push, 0, 44), V(x0, 0, EDGE + 1), star
	w.over = V(math.max(right, half) + 1.6 - 26, 0, 36) -- where the box comes down: its right end is the end of the group, the rest is sky
	for i, p in w.pets do
		local x = if p == star then 0 elseif p == B then left + p.b.half else right - p.b.half
		p.to = V(x, 0, if p.last then EDGE + 5.4 - p.b.front else EDGE + 3 - p.b.front)
		p.hides = if p == star then V(1 + push, 0, w.sit.Z - 7.5) elseif p == B then V(x0 + push - 5, 0, w.sit.Z - 6) else V(math.min(half + p.b.half - 3.8, right - 5.4 - p.b.half), 0, w.sit.Z - 19)
		p.opens, p.goes = K.eyes + ({ 0, 0.12, 0.2 })[#w.pets - i + 1], if p.last then K.rise - 0.24 else K.rise - 0.05
		p.inside = V(({ 5, -9, 13 })[#w.pets - i + 1], 0, if p.last then 4 else -6)
		p.eyes = {}
		local own = p.m and (p.m:FindFirstChild("HeadGlow", true) or p.m:FindFirstChild("EyeLGlow", true))
		for _, name in { "LidL", "LidR" } do -- what shines in the dark: its own eyes, narrow and in their own colour
			local lid = p.m and p.m:FindFirstChild(name, true)
			if lid then
				local e = mine(w, Instance.new("Part"))
				e.Name, e.Anchored, e.CanCollide, e.CanQuery, e.CanTouch, e.CastShadow = "Eye", true, false, false, false, false
				e.Material, e.Color = Enum.Material.Neon, if own then own.Color else Color3.fromRGB(255, 244, 190)
				local size = V(math.max(1.1 * lid.Size.X, 0.7), math.max(0.6 * lid.Size.Y, 0.34), 0.2)
				table.insert(p.eyes, { e = e, lid = lid, size = size, at = CF(0, 0, -0.5 * lid.Size.Z - 0.1) * ANG(0, 0, rad(if name == "LidL" then -14 else 14)) })
				e.Size, e.CFrame, e.Parent = size, w.Space * GONE, w.Folder
			end
		end
	end

	-- the balloons: a body, a shine, a knot and a string each, moved all at once
	w.parts, w.cfs, w.bunch = {}, {}, {}
	w.cords = mine(w, Instance.new("Part")) -- (they hang in the bunch's space)
	w.cords.Name, w.cords.Size, w.cords.Transparency, w.cords.Anchored, w.cords.CanCollide, w.cords.CanQuery, w.cords.CanTouch, w.cords.CastShadow = "Cords", V(1, 1, 1), 1, true, false, false, false, false
	w.cords.CFrame, w.cords.Parent = w.Space * GONE, w.Folder
	table.insert(w.parts, w.cords)
	local colors = { w.skin[1], w.skin[2], w.rare, Color3.fromRGB(255, 122, 178), Color3.fromRGB(96, 196, 255), Color3.fromRGB(250, 246, 255) }
	for i, at in BUNCH do
		local color, b = colors[(i * 2 + i // 4) % #colors + 1], { at = at, first = #w.parts }
		b.color = color
		local ball = Sets.Parts(mine(w, w.Prop("GiftBalloon", GONE)))[1]
		ball.Color, ball.CastShadow = color, false
		table.insert(w.parts, ball)
		local quarter = ANG(0, -math.round((0.3 * i + 0.35) / (PI / 2)) * PI / 2, 0) -- the shine on that of its four sides which looks at the lens
		b.shine = {}
		for k, e in SHINE do
			b.shine[k] = quarter * CF(e[2])
		end
		for _, e in { { SHINE[1][1], color:Lerp(WHITE, SHINE[1][3]), quarter }, { SHINE[2][1], color:Lerp(WHITE, SHINE[2][3]) }, { SHINE[3][1], color:Lerp(WHITE, SHINE[3][3]) }, { V(2, 1.3, 2), color:Lerp(Color3.new(), 0.15) } } do
			local q = mine(w, Instance.new("Part"))
			q.Name, q.Anchored, q.CanCollide, q.CanQuery, q.CanTouch, q.CastShadow = "Bit", true, false, false, false, false
			q.Material, q.Color, q.Size, q.CFrame, q.Parent = Enum.Material.SmoothPlastic, e[2], e[1], w.Space * GONE, w.Folder
			table.insert(w.parts, q)
		end
		b.round, b.cord = ROUND[i], Instance.new("Beam")
		for k = 0, 1 do
			local a = Instance.new("Attachment")
			a.Parent = w.cords
			b.cord["Attachment" .. k] = a
		end
		b.cord.Width0, b.cord.Width1, b.cord.FaceCamera, b.cord.Segments, b.cord.LightInfluence = 0.15, 0.1, true, 18, 0
		b.cord.Color, b.cord.Transparency, b.cord.Parent = ColorSequence.new(color:Lerp(WHITE, 0.55), Color3.fromRGB(214, 200, 236)), NumberSequence.new(0), w.cords
		w.bunch[i] = b
	end
	-- clouds it sinks past, clear of its way and of the lid's: they rush up at both sides of the lens and behind him
	for i, c in { { -39, 262, 9, 3 }, { 34, 214, 10, 3.2 }, { -34, 158, 11, 3 }, { 35, 104, 12, 3.2 }, { -92, 236, -74, 5 }, { 78, 180, -96, 5 }, { -84, 128, -92, 5.4 }, { 92, 82, -70, 5 }, { 10, 152, -118, 5.6 }, { -20, 226, -122, 5 } } do
		mine(w, w.Cloud(if i % 2 == 0 then "Wad2" else "Wad1", WAY3 * CF(c[1], c[2], c[3]) * ANG(0, i, 0), c[4], CLOUD))
	end

	local size, mm = workspace.CurrentCamera.ViewportSize, 19
	local wide = 12 / mm * size.X / math.max(size.Y, 1)
	local mid, whole, H = (left + right) / 2, right - left, math.max(w.rim + 0.8, 7.4)
	local near, aim = Sets.Frame({ Eye = 1.8, Mm = mm, Top = H, Front = 1.5, Near = 3.4, FeetAt = 0.87, TopAt = 0.2, From = math.max(9, whole / (0.98 * wide) + 1) })
	local off = mid + 0.16 * wide * near
	local beside = 6 * math.max(wide, 1.1) + 3 -- clear of the way of the lens on a narrow screen too
	w.near = { V(off, 1.8, EDGE + 1 + near), V(mid + 0.29 * wide * near, aim, EDGE + 1) }
	w.beds = {}
	for i, b in { { math.max(off + 0.85 * wide * near, right + 9), -4, 0.3 }, { off + beside, near - 6, 3.4 } } do
		w.beds[i] = WAY3 * CF(b[1], 0, EDGE + 1 + b[2]) * ANG(0, b[3], 0)
	end

	local cues, shots, cue, sound, shot = book()
	local function at3(v)
		return w.Space * WAY3 * v
	end
	ask(w, cue)
	sound(0, "BedSky")
	sound(0.5, "WingFlapBig")
	sound(0.9, "WhooshBy", { Land = 0.5 })
	cue(K.grab, { Sfx = "ClothRush", Shake = { 0.4, 0.2 } })
	sound(K.pull, "FallWind", { For = K.burst - K.pull + kit.PULL, Volume = 0.5 })
	cue(K.burst, { Sfx = "HitCrater", Shake = { 2, 0.7 }, Do = function()
		local p, k = at3(FALLS), w.power
		w.Flash(w.rare:Lerp(WHITE, 0.4), 0.2)
		FX.Burst("GiftLand", function()
			return FXKit.layers(Sets.Core(50), R.embers(30, 70), R.confetti(36, w.skin[1], w.skin[2], 90), R.twinkles(16), Sets.Flutter(TX.petal, 22, 2, 70, kit.PETAL))
		end, p + V(0, 30, 0), w.rare, 1 + 0.35 * k)
		FX.Ring({ At = p, R0 = 24, R1 = 120, Sec = 0.8, H = 18, Color = WHITE:Lerp(w.skin[2], 0.5) })
		FX.Chunks({ At = p + V(0, 1, 0), N = 34, R = 26, Dir = V(0, 1, 0), Spread = 1, Speed = 86, Size = { 0.8, 2.6 }, Near = 14, Life = 1.5, G = 90, Colors = kit.TURF })
		FX.Dust({ At = p + V(0, 2, 0), N = 24, R = 26, Out = 44, S0 = 6, S1 = 18, Life = 1.2, Color = kit.DUST, Alpha = 0.45, Rise = 5 })
		if kit.COIN and w.cash then
			FX.Burst("GiftCoins", coins(kit.COIN), p + V(0, 40, 0), nil, 0.4 + k)
		end
	end })
	sound(K.burst, "HitBoom", { Volume = 0.5 })
	sound(K.burst, "HitMagic", { Volume = 0.7 })
	sound(K.burst + 0.1, "MoonBoing")
	cue(K.sits, { Sfx = "BodyThud", Shake = { 0.6, 0.25 }, Do = function()
		FX.Dust({ At = at3(w.sit + V(0, 0.4, -2)), N = 9, R = 1.6, Out = 18, S0 = 0.8, S1 = 2.4, Life = 0.6, Color = kit.DUST, Alpha = 0.6, Clear = (w.Space * WAY3):VectorToWorldSpace(V(0, 0, 1)) })
	end })
	sound(K.slam - 0.45, "GiftFall", { Land = 0.45 })
	local air, start = weather(w)
	cue(K.slam, { Sfx = "BoxSlam", Shake = { 1.4, 0.4 }, Do = function() -- shut: dark, but not black
		Sets.Look({ Light = { Brightness = 0.15, ExposureCompensation = -0.6, Ambient = Color3.fromRGB(32, 26, 66), OutdoorAmbient = Color3.fromRGB(36, 30, 74) } }, 0.05)
		for _, p in w.pets do -- shapes only: then somebody opens his eyes
			if p.m then
				kit.veil(st, p, true)
			end
		end
		for _, x in { -1, 1 } do
			FX.Dust({ At = at3(V(w.sit.X + 6 * x, 0.6, w.sit.Z - 8)), N = 7, R = 3, Out = 8, S0 = 1, S1 = 3, Life = 0.7, Color = kit.DUST, Alpha = 0.55 })
		end
	end })
	sound(K.slam, "HitSub")
	sound(K.eyes, "FingerFlick", { Pitch = 0.8 })
	sound(K.eyes + 0.12, "FingerFlick", { Pitch = 1.1, Volume = 0.6 })
	sound(K.eyes + 0.16, "TeethChatter", { For = 0.4, Volume = 0.7 })
	cue(K.rise, { Sfx = "StoneRise", Opts = { Pitch = 1.2, Volume = 0.7 }, Shake = { 0.6, 0.3 }, Keep = true, Do = function()
		local l = air.Light
		Sets.Look({ Light = { Brightness = l.Brightness, ExposureCompensation = l.ExposureCompensation, Ambient = l.Ambient, OutdoorAmbient = l.OutdoorAmbient } }, 0.4)
		for _, p in w.pets do
			if p.m then
				kit.veil(st, p)
			end
		end
	end })
	sound(K.stand - 0.1, "CrowdPets", { Volume = 0.6 })
	sound(K.stand, "WoodCreak", { Volume = 0.6 })
	for _, p in w.pets do
		cue(K.slam, { Keep = true, Do = function()
			if p.m then
				st.pvc.SetRevealAir(p.m, false)
			end
		end })
	end
	local named, length, settle = tell(w, cue, function()
		return at3(V(mid + 9, 2, EDGE - 9)) -- (behind them)
	end)
	w.sees = named - 0.4 -- he opens his eyes, looks up, looks at who carries it
	if star then
		sound(w.sees + 0.3, "PetGreet", { Volume = 0.6 })
	end

	-- one take: the shots only change the glass and the light
	local function cam()
		return at3((lens(w)))
	end
	local function look()
		local _, l = lens(w)
		return at3(l)
	end
	local sky = { Tint = Color3.fromRGB(255, 250, 240), Contrast = 0.1, Saturation = 0.12, In = 0.1 }
	shot(0, { Cam = cam, Look = look, Mm = { 18, 20 }, Hand = 0.4, Ease = "InOut", Grade = sky })
	shot(K.pull - 0.05, { Cam = cam, Look = look, Mm = 20, Hand = 0.4 })
	shot(K.burst, { Cam = cam, Look = look, Mm = { 20, 18 }, Hand = 0.5, Ease = "InOut" })
	shot(K.slam, { Cam = cam, Look = look, Mm = { 18, 25 }, Hand = 0.3, Ease = "Out", Grade = { Tint = Color3.fromRGB(214, 200, 255), Contrast = 0.06, Saturation = 0.05, In = 0.03 } })
	shot(K.rise, { Cam = cam, Look = look, Mm = { 25, mm }, Hand = 0.4, Ease = "InOut", Grade = { Tint = Color3.fromRGB(255, 250, 240), Contrast = 0.1, Saturation = 0.12, In = 0.45 } })
	shot(named - 0.3, { Cam = cam, Look = look, Mm = mm, Hand = 0.4 })

	w.acts = { { 0, "reachUp", CHASE, 0.01 }, { K.grab - 0.12, "fallBrace", HANG, 0.14 }, { K.burst + 0.02, "flail", TUMBLES, 0.1 }, { K.sits - 0.1, "gasp", SITS, 0.1 }, { K.slam - 0.2, "gasp", DUCKS, 0.12 }, { K.eyes + 0.06, "gasp", PEEPS, 0.14 },
		{ K.rise + 0.02, "brace", HOLDS, 0.2 }, { w.sees, "gasp", HOLDS, 0.12 }, { w.sees + 0.7, "openArms", SHEEPISH, 0.35 } }
	local track = {}
	for _, a in w.acts do
		table.insert(track, { a[1], a[2], a[4] })
	end
	return { Length = length, Settle = settle, Track = track, Shots = shots, Cues = cues, Slow = { { At = K.slam - 0.34, Speed = 0.3, For = 0.35, In = 0.05, Out = 0.06 } }, Look = air, Start = start }
end

function Float.Step(w, film, dt)
	local K, S, me, st, FX, g = w.K, w.Set, w.Me, w.St, w.FX, w.tug
	local world = w.Space * WAY3
	height(w)
	local function bang() -- one balloon less
		w.bangs += 1
		local b = w.bunch[BANG[w.bangs]]
		if b and not b.gone then
			b.gone = true
			local at = world * (b.cf or CF()).Position
			w.Sfx("BalloonPop", { Pitch = 0.94 + 0.05 * w.bangs })
			w.Shake(0.5, 0.15)
			FX.Burst("GiftBang", function()
				return FXKit.layers(R.stars(8, 40), R.twinkles(5))
			end, at, b.color, 1)
			FX.Chunks({ At = at, N = 9, R = 3, Dir = V(0, 0.4, 0), Spread = 1.4, Speed = 46, Size = { 0.4, 1.5 }, Near = 8, Life = 0.8, G = 50, Colors = { b.color, b.color:Lerp(WHITE, 0.4) } })
		end
	end
	local T = haul(w, film, function(power)
		if w.bangs < #BANG then
			bang()
		end
		me:Flap(0.5 + 0.5 * power)
	end)
	if g.gone and not w.y1 then
		w.y1 = w.y
	end
	if T >= w.hold and g.gone and T < K.burst + 0.1 then -- it gives: the rest of them, one after the other, but for three
		while w.bangs < math.floor(#BANG * span(T, w.hold - 0.06, K.burst - 0.02)) do
			bang()
		end
	end
	local now = film.Real
	local box = boxAt(w, T)
	w.box = WAY3 * box
	w.Show(S.low, true)
	w.Show(S.decks, false)
	w.Show(S.deck, true)
	w.Show(S.sea, T < K.burst - 0.1)
	-- the lid goes up with the last three, and out of the picture
	local q = T - K.burst
	local lid = if q < 0 then lidOf(box, 0) else CF(FALLS + V(-46 * q, 45 + 190 * (1 - math.exp(-0.9 * q)), -30 * q)) * ANG(0.25 * math.sin(3 * q), 0.4 * q, 0.2 * math.sin(2.3 * q))
	put(w, w.box, if T >= K.slam then GONE else WAY3 * lid)
	local bunch = lid * CF(0, -36, 0)
	w.under = WAY3 * bunch -- where the box is, or would be, under its lid: the ribbons go with that
	w.cfs[1] = if T >= K.slam then w.Space * GONE else world * bunch
	for i, b in w.bunch do
		local n = b.first
		if b.gone or T >= K.slam then
			b.cord.Enabled = false
			for k = 1, 5 do
				w.cfs[n + k] = w.Space * GONE
			end
		else
			local a = 1.7 * now + 2.1 * i
			b.cf = bunch * CF(b.at + V(0.5 * math.sin(a), 0.4 * math.sin(1.3 * a) - 1.4 * g.jerk, 0.5 * math.cos(0.9 * a))) * ANG(0.06 * math.sin(a), 0.3 * i, 0.08 * math.cos(1.1 * a))
			w.cfs[n + 1] = world * b.cf
			for k, at in b.shine do
				w.cfs[n + 1 + k] = world * b.cf * at
			end
			w.cfs[n + 5] = world * b.cf * CF(0, -5.7, 0)
			cord(b, bunch:PointToObjectSpace(b.cf * V(0, -6.2, 0)))
		end
	end
	workspace:BulkMoveTo(w.parts, w.cfs, Enum.BulkMoveMode.FireCFrameChanged)

	-- the pets: in it while it flies and turns; in the dark behind him; then under its edge, the rarest with the edge on its head
	for i, p in w.pets do
		if p.m then
			local cf
			if T < K.slam then
				cf = GONE -- the lid is shut: nothing of them to be seen, nothing to be drawn
				if T >= K.burst then -- it goes over: they look out of it
					cf = box * CF(p.inside.X, 30 - p.b.front, p.inside.Z) * ANG(PI / 2, 0, 0) * ANG(0, PI, 0) * CF(0, -p.b.eye.Y, 0)
				end
			else
				local u = smooth(span(T, p.goes, if p.last then K.stand - 0.04 else K.word + 0.1))
				local at = p.hides:Lerp(p.to, u) + V(if p.last then 1.6 * math.sin(PI * u) else 0, 0, 0)
				st.pvc.SetRevealGait(p.m, u * (p.to - p.hides).Magnitude, u > 0 and u < 1)
				local turn = if p.last then 0.24 * smooth(span(T, w.sees + 0.1, w.sees + 0.45)) else 0 -- it looks at him: well?
				cf = CF(at) * ANG(0, PI + turn, 0) * CF(0, -p.b.low, 0)
			end
			p.cf = cf
			st.pvc.MoveRevealPet(p.m, world * cf, true)
			local open = if T < p.opens or T > K.stand then 0 else smooth(span(T, p.opens, p.opens + 0.07)) * (1 - math.sin(PI * span(T, p.opens + 0.24, p.opens + 0.34))) * (1 - span(T, K.rise - 0.04, K.rise + 0.02)) -- shut before the light comes
			for _, e in p.eyes do
				e.e.CFrame = if open > 0.05 then e.lid.CFrame * e.at else w.Space * GONE
				if open > 0.05 then
					e.e.Size = V(e.size.X, e.size.Y * open, e.size.Z)
				end
			end
		end
	end
	if (T >= K.slam) ~= (w.grown == true) then -- in the dark the flowers he sat in make room, and others stand before the last picture
		w.grown = T >= K.slam
		for i in w.beds do
			S.tufts[i].Parent = if w.grown then w.Folder else nil
		end
		S.low[1].Parent = if w.grown then nil else w.Folder
	end
	if w.grown then
		for i, at in w.beds do
			S.tufts[i]:PivotTo(w.Space * at * ANG(0.035 * math.sin(T * 1.9 + i * 2), 0, 0.045 * math.sin(T * 1.4 + i)))
		end
	end

	-- the light: with him in the air; a little of it in the dark; then from under the edge, and in the box behind them
	local light = smooth(span(T, K.rise, K.stand))
	S.glow.Color = if T < K.slam then LAMP elseif T < K.rise then Color3.fromRGB(176, 150, 255) else LAMP:Lerp(w.rare, 0.15)
	S.glow.Parent.Position = world * (if T < K.burst then FALLS + V(4, height(w) + 86, 22) elseif T < K.slam then w.sit + V(3, 8, 9) else (w.sit + V(-1, 5, 8)):Lerp(V(w.holds.X + 2, 9, w.holds.Z - 12), light))
	S.glow.Brightness = if T < K.slam then 0.5 elseif T < K.rise then 0.6 else 0.6 + 0.3 * light

	-- him
	local x = w.extra
	table.clear(x)
	me.Extra = x
	me.Look, me.Grounded = nil, T >= K.sits - 0.02
	w.kit.own(me, x, w.acts, T)
	local function add(j, v)
		x[j] = (x[j] or V()) + v * rad(1)
	end
	local bend = nil
	local grip = FALLS + V(0, w.y, 0) + GRIP
	if T < K.grab then
		local u = smooth(span(T, 0.1, K.grab))
		local a, c, e = V(40, -30, 44), V(30, 84, 34), GRIP - V(0, 4.4, 0)
		local at = a * (1 - u) ^ 2 + c * (2 * u * (1 - u)) + e * u * u
		local way = ((c - a) * (1 - u) + (e - c) * u) * V(1, 1, 1) + V(0, 6, 0)
		local close = smooth(span(T, K.grab - 0.3, K.grab))
		me:FlyAt(world * (FALLS + V(0, w.y, 0) + at), world:VectorToWorldSpace(way:Lerp(V(0.2, 0.1, 1), close).Unit), 0.4 * math.sin(3 * T) * (1 - close), 60 * (1 - close))
		add("LLeg", deg(14 * math.sin(15 * T)))
		add("RLeg", deg(-14 * math.sin(15 * T)))
	elseif T < K.burst then
		local j, k = g.jerk, g.far
		local swing = (0.16 + 0.1 * k) * math.sin(2.7 * (now - 1)) + 0.12 * j * g.side
		me.Feet = world * CF(grip) * ANG(0.12 * math.sin(2.1 * now) - 0.14 * k, 0, swing) * ANG(0, PI - 0.22, 0) * CF(0, -7 + 2.3 * j, 0)
		add("LArm", deg(-34 * j))
		add("RArm", deg(-34 * j))
		add("LElbow", deg(104 * j))
		add("RElbow", deg(104 * j))
		add("Waist", deg(-14 * j, 0, 6 * math.sin(2.7 * now)))
		add("Neck", deg(24 * j + 30 * k * j - 12 * k * (1 - j), 12 * math.sin(1.9 * now), 0)) -- up at the balloons, down at the meadow
		add("LLeg", deg(84 * j + 20 * math.sin(6 * now) * (1 - j) * (0.4 + k)))
		add("RLeg", deg(70 * j - 20 * math.sin(6 * now) * (1 - j) * (0.4 + k)))
		add("LKnee", deg(-96 * j - 14 * k))
		add("RKnee", deg(-90 * j - 14 * k))
	elseif T < K.sits then
		local at, u = dropAt(w, T)
		me.Feet = world * CF(at) * ANG(0, PI - 0.22, 0) * ANG(-2 * PI * smooth(u), 0, 0.5 * math.sin(PI * u)) * CF(0, -3, 0)
		local k = 24 * math.sin(22 * T)
		add("LArm", deg(k))
		add("RArm", deg(-k))
		add("LLeg", deg(-k))
	else
		local go = smooth(span(T, K.rise + 0.18, K.stand + 0.18)) -- after the lens, not into it
		local at = w.sit:Lerp(w.holds, go)
		me.Feet = world * CF(at) * ANG(0, PI - 0.1 * (1 - go), 0)
		local up = smooth(span(T, K.sits + 0.12, K.sits + 0.32)) * (1 - span(T, K.slam - 0.2, K.slam - 0.1))
		add("Neck", deg(44 * up - 14 * math.sin(PI * span(T, K.sits, K.sits + 0.2)), 0, 0)) -- what falls there? Oh
		local see = smooth(span(T, K.eyes + 0.2, K.eyes + 0.42)) * (1 - smooth(span(T, K.rise, K.rise + 0.12))) -- somebody is behind him
		add("Neck", deg(0, -58 * see, 0))
		add("Waist", deg(0, -20 * see, 1.4 * math.sin(60 * T) * span(T, K.eyes, K.eyes + 0.1) * (1 - go)))
		if go > 0 and go < 1 then
			local a = 40 * math.sin(24 * T)
			add("LLeg", deg(a))
			add("RLeg", deg(-a))
		end
		local tired = go * (1 - smooth(span(T, w.sees + 0.7, w.sees + 0.9))) -- how it weighs
		local shake = 1.6 * math.sin(47 * T) * tired
		add("LArm", deg(shake, 0, shake))
		add("RArm", deg(-shake, 0, shake))
		add("Waist", deg(2 * math.sin(3 * T) * tired + 0.6 * shake))
		add("LKnee", deg(-7 * tired * (1 + math.sin(3 * T))))
		add("LLeg", deg(5 * tired * (1 + math.sin(3 * T))))
		local finds = smooth(span(T, w.sees, w.sees + 0.16))
		local over = smooth(span(T, w.sees + 0.36, w.sees + 0.56))
		add("Neck", deg(46 * finds * (1 - over), -62 * over * (1 - 0.5 * smooth(span(T, w.sees + 0.9, w.sees + 1.3))), 0))
	end
	bend = if T >= K.sits - 0.05 then { -14, 58, -24, 44 } else nil
	me:Mode(if T < K.grab then "fly" elseif T < K.sits then "shake" else "idle")
	me:Bend(bend, bend)
end

function Float.Late(w, film)
	local K, me, T, now, g = w.K, w.Me, film.T, film.Real, w.tug
	if not w.box then
		return
	end
	local on = T < K.burst + 0.5
	ribbons(w, { on, on, on, false })
	if not on then
		return w.kit.pleats(w)
	end
	local set = w.Space:Inverse()
	local base = w.under
	local up = V(0, 1, 0)
	local held = T >= K.grab - 0.06 and T < K.burst
	local hand, fist = set * me.Hand.Position, set * (me.Model:FindFirstChild("LeftHand") or me.Model:FindFirstChild("Left Arm") or me.Hand).Position
	if not held then
		local mid = base * (GRIP + V(0.8 * math.sin(3 * now), 0, 0))
		hand, fist = mid + V(0, 0.8, 0), mid - V(0, 0.8, 0)
	end
	local from, top = base * V(0, 50, 3), base * V(0, 94, 0)
	lay(w, 1, function(s) -- from the bow through the one fist and the other into the bunch
		local p = if s < 0.375 then from:Lerp(fist, s / 0.375) elseif s > 0.625 then hand:Lerp(top, (s - 0.625) / 0.375) else fist:Lerp(hand, (s - 0.375) / 0.25)
		return p + base:VectorToWorldSpace(V((0.5 + 0.8 * g.jerk) * math.sin(9 * s - 9 * now), 0, 0)) * math.sin(PI * math.max(math.abs(2 * s - 1) - 0.25, 0) / 0.75)
	end, function(s)
		return (if held then 0.95 else 1.2) + 3.8 * math.max((math.abs(2 * s - 1) - 0.25) / 0.75, 0) ^ 1.2
	end, base:VectorToWorldSpace(V(1, 0, 0)), nil)
	for h = 1, 2 do
		w.kit.pleats(w, h, if held then w.Set.strands[1].ends[if h == 1 then 6 else 4].CFrame else nil)
	end
	for j = 2, 3 do -- two more stream up from the lid the faster it sinks
		local side = if j == 2 then -1 else 1
		local a, over = base * V(3.4 * side, 46.6, 6.2), base * V(15 * side, 45.2, 27.8) -- over the edge between the bow's loops
		local tail = blown(over, base:VectorToWorldSpace(V(9 * side, -10 + 26 * smooth(g.far * 3), 5)), now, 2.6)
		lay(w, j, function(s)
			return if s < 0.34 then a:Lerp(over, s / 0.34) else tail((s - 0.34) / 0.66)
		end, 5, base:VectorToWorldSpace(V(1, 0, 0)), nil)
	end
end

return { nil, Run, Float }
