--!strict
-- PetPenLife (Day 21, qa/canvas/15-pet-animations boards v1-04 pen life T1-T5 and v1-06 performance): what a near pen pet
-- does with its rests (PenWalk keeps the server-clock path; everything here is a local detour that returns to it), the
-- life layer's drives while it walks, its neighbours' answers, and the world effects (dust, sparkles, "!", hearts and
-- z's over the head, wing Trails, the proud outline, the light shaft, the blessing Beam, T5's set piece; what a
-- rarity does to the ground and the air round it is Pets/TierAura's). Caps from the performance board: 25 particles a
-- burst, T3 at most 2 signature tricks across the hub (in view), T4 one blessing a pen, T5 one set piece across the hub,
-- once a visit, 2 pooled afterimages. A pen with a
-- Legendary or Mythic pet has the T3 board's rock at its back (local to this client).
-- 2026-12-27 (owner: "maybe special animations for the top 2 rarities"): an Ascended or a Primordial has a show of its own in the pen (rig.show, the data in
-- Pets/Moves/Top): it rises and calls, the mark under it answers, the others look at it; in its own slot of the pen's plan (PenWalk.Glory), and
-- once when its player comes near.
--   PetPenLife.Attach(d, species, rarity)   the actor (d.life) and the pen state (d.pl) for a display
--   PetPenLife.Frame(now)                   once a frame, before any Step: the hub-wide caps
--   PetPenLife.Step(d, dt, now, c) -> (ox, oz, face?)  drives for this frame; ox, oz = detour off the walk (plot-local);
--       d.pl.travel > 0 while it is off its walk (1 = it stands at d.pl.fx, fz), d.pl.side while it goes round the rock
--   PetPenLife.Tap(d, now)                  somebody tapped it: it stops where it is and makes its signature move
--   PetPenLife.Rest(d)                      no life this frame any more: its act and its world effects end
--   PetPenLife.Detach(d)
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PetLife = require(script.Parent:WaitForChild("PetLife"))
local PenWalk = require(script.Parent:WaitForChild("PenWalk"))
local TierAura = require(script.Parent:WaitForChild("TierAura") :: ModuleScript) :: any
local V, E = PetLife.V, PetLife.E
local clamp, lerp, span, sm, bump, hold = E.clamp, E.lerp, E.span, E.sm, E.bump, E.hold
local WorldConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WorldConfig") :: ModuleScript) :: any
local PEN = WorldConfig.Pen
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any

local FXKit: any = nil
do
	local ok, res = pcall(function()
		return require(script.Parent.Parent:WaitForChild("Flight", 10):WaitForChild("FXKit", 10) :: ModuleScript)
	end)
	if ok then
		FXKit = res
	end
end
local function tex(name: string): string
	return if FXKit then FXKit.tex(name) or "" else ""
end

local PetPenLife = {}
local TIER_OF = { Common = 1, Uncommon = 1, Rare = 2, Epic = 2, Legendary = 3, Mythic = 3, Sacred = 4, Divine = 4,
	Celestial = 4, Eternal = 4, Cosmic = 4, Supreme = 4, Secret = 5, Ascended = 5, Primordial = 5 }
local MOTIF_COL = { Sacred = Color3.fromRGB(255, 231, 160), Divine = Color3.fromRGB(255, 179, 71), Celestial = Color3.fromRGB(170, 180, 255),
	Eternal = Color3.fromRGB(255, 122, 136), Cosmic = Color3.fromRGB(240, 90, 255), Supreme = Color3.fromRGB(255, 255, 255) }
local TEAL = Color3.fromRGB(40, 255, 230)
local GREEN = Color3.fromRGB(125, 255, 106)
local DUST = Color3.fromRGB(235, 230, 210)
-- the Secret's set piece: what the light of the world does (its tint and how much of it, brightness, saturation, contrast)
local AWE = { sfx = "RevealSecret", tint = Color3.fromRGB(120, 220, 210), light = { 0.6, -0.15, -0.3, 0.15 } } -- the colours drain out of it

-- acts (board seconds); a rest slot plays one sequence, then the life layer alone
local DUR: { [string]: number } = {
	sniff = 1.6, notice = 0.8, run = 1.6, greet = 1.6, back = 1.2, groom = 1.8, sleep = 6,
	shake = 1.2, play = 5.0, mate = 5.0, trick = 1.4, proud = 1.0, nap = 6,
	torock = 1.4, perch = 1.2, pose = 1.2, windup = 0.8, leap = 1.0, land = 0.8, proud3 = 1.2, sleep3 = 6,
	bless = 1.4, notice4 = 1.0, levitate = 1.2, show = 1.4, descend = 1.0, regal = 1.2, sleep4 = 6,
	still = 2.0, far = 1.0, blink = 1.2, slowblink = 1.0, setpiece = 1.6, shadow = 2.0, sleep5 = 6,
	glory = 5, -- a show of its own, as long as that is
	move = 2.4, -- its signature move (CreatureMoves), as long as that is
}
local RESTS: { [number]: { { string } } } = {
	[1] = { { "sniff" }, { "groom" }, { "sniff", "groom" } },
	[2] = { { "play" }, { "trick", "proud" }, { "play" }, { "shake" } },
	[3] = { { "torock", "perch", "pose", "windup", "leap", "land", "proud3" }, { "pose" }, { "torock", "perch", "pose", "windup", "leap", "land", "proud3" } },
	[4] = { { "bless" }, { "levitate", "show", "descend" }, { "regal" } },
	[5] = { { "still" }, { "blink" }, { "still", "slowblink" } },
}
local CALM = { { "still" }, { "still", "slowblink" }, { "groom" } } -- the two rarest between their shows, in place of the Secret's blink-steps
local SLEEP = { "sleep", "nap", "sleep3", "sleep4", "sleep5" }
-- a pet with more than this many studs from its middle to its nose is a giant (owner, 2026-12-23: sizes up to 7x): too big
-- for the rock, a chase or a nap heap. It leaps from where it stands, and what comes off it stays of a size to look at
local GIANT = 6.5
-- acts that go on when the walk's next move begins, before they have left its path (d.pl.travel 0)
local AWAY = { notice = true, run = true, far = true, blink = true, play = true, mate = true, torock = true }

local folder: Folder? = nil
local function host(): Instance
	if not folder or not folder.Parent then
		local f = Instance.new("Folder")
		f.Name = "PetLifeFX"
		f.Parent = workspace
		folder = f
	end
	return folder :: Folder
end

local function anchor(size: Vector3): Part
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency, p.Size, p.CFrame = 1, size, CFrame.new(0, -500, 0)
	p.Parent = host()
	return p
end

-- shared emitters, one per colour (a colour change would repaint the particles already out)
local emitters: { [string]: { a: Attachment, e: ParticleEmitter } } = {}
local emitPart: Part? = nil
local alive = 0 -- particles out (estimate), < 400 (PERF board)
local function emitter(key: string, col: Color3, texName: string, size: number, speed: number, life: number, up: number, drag: number)
	local em = emitters[key]
	if em then
		return em
	end
	if not emitPart or not emitPart.Parent then
		emitPart = anchor(Vector3.new(0.2, 0.2, 0.2));
		(emitPart :: Part).CFrame = CFrame.new()
	end
	local a = Instance.new("Attachment")
	a.Parent = emitPart
	local e = Instance.new("ParticleEmitter")
	e.Rate, e.Enabled = 0, true
	e.Texture = tex(texName)
	e.Color = ColorSequence.new(col)
	e.LightEmission, e.LightInfluence = 0.8, 0
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, size), NumberSequenceKeypoint.new(1, 0) })
	e.Transparency = NumberSequence.new(0, 1)
	e.Lifetime = NumberRange.new(life * 0.7, life)
	e.Speed = NumberRange.new(speed * 0.5, speed)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Acceleration = Vector3.new(0, up, 0)
	e.Drag = drag
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-90, 90)
	e.Parent = a
	em = { a = a, e = e }
	emitters[key] = em
	return em
end
local function emit(kind: string, pos: Vector3, n: number, col: Color3, scale: number)
	n, scale = math.min(25, math.floor(n + 0.5)), math.min(scale, 4)
	if n <= 0 or alive > 380 then
		return
	end
	local key = kind .. col:ToHex() .. math.floor(scale * 4)
	local em
	if kind == "dust" then
		em = emitter(key, DUST, "vfx_dust", 0.9 * scale, 2 * scale, 0.6, 1.2 * scale, 3)
	elseif kind == "mote" then
		em = emitter(key, col, "vfx_glow", 0.35 * scale, 0.6 * scale, 1.6, 1 * scale, 0.5)
	elseif kind == "ember" then
		em = emitter(key, col, "vfx_ember", 0.3 * scale, 0.5 * scale, 1.4, 1.2 * scale, 0.5)
	elseif kind == "wind" then
		em = emitter(key, col, "vfx_glow", 0.4 * scale, 5 * scale, 1, 0, 0)
		em.e.SpreadAngle = Vector2.new(6, 6)
		em.a.WorldCFrame = CFrame.Angles(0, 0, math.pi / 2) -- streams sideways past the pet
	else
		em = emitter(key, col, "vfx_star4", 0.55 * scale, 5 * scale, 0.8, -4 * scale, 1.5)
	end
	em.a.WorldPosition = pos
	em.e:Emit(n)
	alive += n
	task.delay(1.6, function()
		alive -= n
	end)
end

-- timed world pieces: billboards; stepped by PetPenLife.Frame. What marks the ground is Pets/TierAura's (the owner: no
-- circles in a pen, it is free to roam)
type Piece = { t: number, life: number, step: (u: number) -> (), done: () -> () }
local pieces: { Piece } = {}
-- over the head: "!", a heart or a z, rising and fading (BillboardGui on the pet's head). Pooled: the sculpted letters of a
-- UITheme.label cost more to build than to keep
local headPool: { [string]: { BillboardGui } } = { bang = {}, heart = {}, z = {} }
local function overHead(part: BasePart, kind: string, life: number, rise: number, up: number, size: number)
	rise, size = math.min(rise, 5), math.min(size, 5)
	local g = table.remove(headPool[kind]) or Instance.new("BillboardGui")
	local el = g:FindFirstChildWhichIsA("GuiObject") :: any
	if not el then
		g.LightInfluence = 0
		if kind == "heart" then
			el = Instance.new("ImageLabel")
			el.Image, el.ImageColor3 = tex("vfx_heart"), Color3.fromRGB(255, 90, 138)
			el.BackgroundTransparency, el.Size = 1, UDim2.fromScale(1, 1)
			el.Parent = g
		else
			el = UITheme.label(g, { Text = if kind == "bang" then "!" else "z", Color = if kind == "bang" then Color3.fromRGB(255, 210, 63) else Color3.fromRGB(234, 246, 255) })
		end
	end
	g.Size, g.StudsOffsetWorldSpace = UDim2.fromScale(size, size), Vector3.new(0, up, 0)
	g.Adornee, g.Enabled = part, true
	g.Parent = host()
	table.insert(pieces, { t = 0, life = life, step = function(u)
		g.StudsOffsetWorldSpace = Vector3.new(if kind == "z" then u * 0.8 else 0, up + rise * u, 0)
		el[if kind == "heart" then "ImageTransparency" else "TextTransparency"] = if kind == "bang" then (if u > 0.75 then (u - 0.75) / 0.25 else 0) else u
		if kind == "z" then
			g.Size = UDim2.fromScale(size * (1 + u * 0.8), size * (1 + u * 0.8))
		end
	end, done = function()
		g.Enabled, g.Adornee = false, nil
		table.insert(headPool[kind], g)
	end })
end

-- the Legends' rock (the T3 board's rock in steps like the map's, scaled to the pet): one a pen, where PetVisualController
-- has found free grass for it (PetPenLife.Rock); a full pen has none
-- x, z, top = where a pet stands on it; cx, cz, r = what the others walk round; by = the pet that has it
type Rock = { m: Model, x: number, z: number, top: number, cx: number, cz: number, r: number, by: any }
local rocks: { [number]: Rock } = {}
local rockAt: { [number]: Vector3 } = {}
function PetPenLife.Rock(plot: number, at: Vector3?)
	if rockAt[plot] ~= at then
		rockAt[plot] = at :: any
		if rocks[plot] then
			rocks[plot].m:Destroy()
			rocks[plot] = nil
		end
	end
end
local function rockUp(d: any)
	local k = math.min(d.life.k, 2.4)
	local x, z = rockAt[d.plot].X, rockAt[d.plot].Z
	local m = Instance.new("Model")
	m.Name = "LegendRock"
	local plot = d.ped.Parent
	local studs = if plot then plot:FindFirstChild("Studs", true) else nil -- the pen floor's own stud texture
	for _, b in {
		{ 0, 0.24, 0, 2.9, 0.48, 2.6, "8f8a86" }, { 0.08, 0.7, 0.04, 2.5, 0.44, 2.2, "a09a95" },
		{ -0.1, 1.1, 0.1, 2.1, 0.36, 1.85, "b0aaa4" }, { -0.2, 1.39, 0.12, 1.75, 0.22, 1.55, "c0bab3" },
		{ 1.5, 0.19, -1.1, 0.7, 0.38, 0.62, "a09a95" }, { -1.35, 0.13, -1.25, 0.5, 0.26, 0.5, "b0aaa4" },
	} do
		local p = Instance.new("Part")
		p.Anchored, p.CanTouch, p.Material, p.Color = true, false, Enum.Material.Plastic, Color3.fromHex(b[7] :: string)
		p.Size = Vector3.new(b[4] :: number, b[5] :: number, b[6] :: number) * k
		p.CFrame = d.frame * CFrame.new(x + (b[1] :: number) * k, (b[2] :: number) * k, z + (b[3] :: number) * k)
		if studs then
			studs:Clone().Parent = p
		end
		p.Parent = m
	end
	m.Parent = host()
	rocks[d.plot] = { m = m, x = x - 0.2 * k, z = z + 0.12 * k, top = 1.5 * k, cx = x, cz = z, r = 1.6 * k, by = nil }
end

-- 2027-01-01: the pen has become a better one (Flight/PenStations): everybody in it jumps twice for joy, one a little after the other.
-- Hop = how high a display is in the air for it (studs)
local cheers: { [number]: number } = {} -- plot -> when it began
function PetPenLife.Cheer(plot: number)
	cheers[plot] = os.clock()
end
function PetPenLife.Hop(d: any): number
	local at = cheers[d.plot]
	local x = if at then (os.clock() - at - 0.3 * PenWalk.Rnd(d.walk.seed, 1, 3)) / 0.42 else 9
	return if x > 0 and x < 2 then math.abs(math.sin(math.pi * x)) * math.min(0.45 * d.rig.h, 3) * (if x < 1 then 1 else 0.5) else 0
end

-- hub-wide caps
local sigCount, sigCountNext = 0, 0
local gloryUntil: { [number]: number } = {} -- plot -> when the show there is over: one at a time
local draining = false
local blessing: { [number]: number } = {} -- plot -> until

function PetPenLife.Frame(dt: number)
	sigCount, sigCountNext = sigCountNext, 0
	for i = #pieces, 1, -1 do
		local p = pieces[i]
		p.t += dt
		local u = p.t / p.life
		if u >= 1 then
			p.done()
			table.remove(pieces, i)
		else
			p.step(u)
		end
	end
end

local function headOf(d: any): BasePart?
	local h = d.rig.model:FindFirstChild("Head", true)
	return if h and h:IsA("BasePart") then h else d.rig.model.PrimaryPart
end

function PetPenLife.Attach(d: any, species: string, rarity: string)
	local rig = d.rig
	local ok, PC = pcall(function()
		return require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig") :: ModuleScript) :: any
	end)
	local color = if ok and PC.EventRarities[rarity] then PC.EventRarities[rarity].Color else nil
	rarity = if ok then PC.Like(rarity) else rarity
	local a = PetLife.New(rig, species, rarity, d.walk.seed)
	local tier = TIER_OF[rarity] or 1
	d.life = a
	a.carried = true -- in a pen Pets/PetGait and Pets/PetBody walk it
	a.planted = rig.birds == nil and #rig.gait.limbs > 0 -- and PetGait sits and lies down with it, on its feet: the angles of the life layer are those of the old pets, a dragon's
	-- feet pointed at the sky (the Angel Capybara has a sit of its own)
	d.pl = {
		tier = tier, rarity = rarity, col = Color3.new(1, 1, 1), act = "", at = 0, queue = {}, slot = -99,
		ox = 0, oz = 0, tx = 0, tz = 0, travel = 0, greetT = -99, noticeT = -99, brain = {}, prints = 0, moteT = 0, zT = 0,
		drained = false, farT = -99, ghosts = {}, trails = nil, ended = -99, rx = 0, rz = 0, side = false, held = false,
	}
	d.pl.head = headOf(d)
	d.pl.col = color or MOTIF_COL[rarity] or (if ok and PC.Rarities[rarity] then PC.Rarities[rarity].Color else Color3.new(1, 1, 1))
end

-- the accessory's light: dim 0 lit, 1 asleep (40 %). A part's Color multiplies its vertex colours only without the stud
-- tile (its TextureID), so the tile is off meanwhile
local function dimAcc(L: any, dim: number)
	for _, x in L.acc or {} do
		x.p.TextureID = if dim > 0 then "" else x.tex
		x.p.Color = x.col:Lerp(Color3.new(0, 0, 0), 0.6 * dim)
	end
end

-- the world effects of an act off: it ended or was cut short
local function quiet(L: any)
	dimAcc(L, 0)
	L.acc = nil
	for _, t in L.trails or {} do
		if t:IsA("Trail") then
			t.Enabled = false
		end
	end
	if L.hl then
		L.hl.Enabled = false
	end
	if L.shaft then
		L.shaft.b.Enabled = false
	end
	if L.beam then
		L.beam:Destroy()
		for _, x in L.beamA do
			x:Destroy()
		end
		L.beam, L.beamA = nil, nil
	end
	for _, g in L.eyes or {} do
		g.Enabled = false
	end
end

-- the show is over (now = at once): its handle gives the place back to the everyday move
local function showOver(d: any, now: boolean)
	local rig, L = d.rig, d.pl
	if L.move and (now or not rig.move.on) then
		if now then
			rig.move:Stop()
		end
		rig.move, L.move = L.move, nil
	end
end

function PetPenLife.Rest(d: any)
	local L = d.pl
	if not L then
		return
	end
	quiet(L)
	showOver(d, true)
	local r = rocks[d.plot]
	if r and r.by == d then
		r.by = nil
	end
	table.clear(L.queue)
	L.act, L.travel, L.ox, L.oz, L.rx, L.rz, L.side, L.held, L.play, L.heap, L.base = "", 0, 0, 0, 0, 0, false, false, nil, nil, nil
end

function PetPenLife.Detach(d: any)
	local L = d.pl
	if not L then
		return
	end
	quiet(L)
	showOver(d, true)
	if rocks[d.plot] and rocks[d.plot].by == d then
		rocks[d.plot].by = nil
	end
	for _, g in L.eyes or {} do
		g:Destroy()
	end
	for _, g in L.ghosts do
		g:Destroy()
	end
	if L.trails then
		for _, t in L.trails do
			t:Destroy()
		end
	end
	if L.hl then
		L.hl:Destroy()
	end
	if L.shaft then
		L.shaft.p:Destroy()
	end
	d.pl, d.life = nil, nil
end

local start, stay

function PetPenLife.Tap(d: any, now: number)
	local L = d.pl
	if not L or not d.lifeOn or d.rig.move.on or L.act == "move" or L.held or L.play or L.travel > 0 and L.act ~= "" then
		return -- busy, or in the air
	end
	L.tapped = true
	if d.walk.lift > 0 then
		start(L, { "move" }, now) -- high over the others: it flies on meanwhile
	else
		stay(d, L)
		start(L, { "move", "back" }, now)
	end
	L.dur = d.rig.move.move.Time + 0.15
end

-- it stops where it is, on its way or not: how it stands there, and how far it may turn
function stay(d: any, L: any)
	L.fx, L.fz, L.travel, L.base, L.room = d.x, d.z, 1, d.yaw, if d.walk.moving then 0.2 else d.walk.turn
end

function start(L: any, list: { string }, now: number)
	table.clear(L.queue)
	for i = 2, #list do
		table.insert(L.queue, list[i])
	end
	L.act, L.at, L.dur = list[1], now, nil
end

-- the Secret's set piece: the light of the world changes, for this client only. The pet's flourish (TierAura) follows
local function drain()
	if draining then
		return
	end
	draining = true
	local cc = Instance.new("ColorCorrectionEffect")
	cc.Name = "PetLifeDrain"
	cc.Parent = Lighting
	table.insert(pieces, { t = 0, life = 3.7, step = function(u)
		local tt = u * 3.7
		local k = if tt < 0.4 then tt / 0.4 elseif tt > 3.2 then 1 - (tt - 3.2) / 0.5 else 1
		local l = AWE.light
		cc.TintColor = Color3.new(1, 1, 1):Lerp(AWE.tint, l[1] * k)
		cc.Brightness, cc.Saturation, cc.Contrast = l[2] * k, l[3] * k, l[4] * k
	end, done = function()
		cc:Destroy()
		draining = false
	end })
end

-- an afterimage left by a blink-step: a teal copy of the pet where it stood, fading over 0.7 s (2 pooled per pet)
local function ghost(d: any, L: any)
	local g = table.remove(L.ghosts, 1)
	if not g then
		if #L.ghosts > 2 then
			return
		end
		local c = d.rig.model:Clone()
		for _, x in c:GetDescendants() do
			if x:IsA("BasePart") then
				x.Color, x.Material, x.CastShadow = TEAL, Enum.Material.Neon, false
				if x:IsA("MeshPart") then
					x.TextureID = ""
				end
			elseif not x:IsA("SpecialMesh") then
				x:Destroy()
			end
		end
		g = c
	end
	local model = g :: Model
	local src, dst = {}, {}
	for _, x in d.rig.model:GetDescendants() do
		if x:IsA("BasePart") then
			table.insert(src, x)
		end
	end
	for _, x in model:GetDescendants() do
		if x:IsA("BasePart") then
			table.insert(dst, x)
		end
	end
	for i, p in src do
		if dst[i] then
			dst[i].CFrame = p.CFrame
		end
	end
	model.Parent = host()
	table.insert(pieces, { t = 0, life = 0.7, step = function(u)
		for i, q in dst do
			q.Transparency = if src[i] and src[i].Transparency > 0.99 then 1 else 0.55 + 0.45 * u
		end
	end, done = function()
		model.Parent = nil
		table.insert(L.ghosts, model)
	end })
end

local function sfx(c: any, key: string, vol: number, part: BasePart?)
	if c.sfx then
		c.sfx(key, { Volume = vol * c.duck, At = part })
	end
end

-- wing-tip Trails (or the tail's) for the T3 leap
local function trails(d: any, L: any, on: boolean)
	if not L.trails then
		if not on then
			return
		end
		L.trails = {}
		local model = d.rig.model
		for _, nm in { "WingL", "WingR", "Tail" } do
			local part = model:FindFirstChild(nm, true)
			if part and part:IsA("BasePart") and (#L.trails < 2) and (nm ~= "Tail" or #L.trails == 0) then
				local ext = part.Size * 0.5
				local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
				a0.Position, a1.Position = Vector3.new(0, ext.Y * 0.6, 0), Vector3.new(0, -ext.Y * 0.6, 0)
				if nm ~= "Tail" then -- at the wing's outer edge
					local out = math.sign(model:GetPivot():PointToObjectSpace(part.Position).X) * ext.X
					a0.Position += Vector3.new(out, 0, 0)
					a1.Position += Vector3.new(out, 0, 0)
				end
				a0.Parent, a1.Parent = part, part
				local t = Instance.new("Trail")
				t.Attachment0, t.Attachment1 = a0, a1
				t.Lifetime, t.LightEmission, t.FaceCamera = 0.45, 0.8, true
				t.Color = ColorSequence.new(L.col)
				t.Transparency = NumberSequence.new(0.25, 1)
				t.Enabled = false
				t.Parent = part
				table.insert(L.trails, t)
				table.insert(L.trails, a0)
				table.insert(L.trails, a1)
			end
		end
	end
	for _, t in L.trails do
		if t:IsA("Trail") then
			t.Enabled = on
		end
	end
end

-- the plot-local point inside the fence nearest to `rel` (plot-local), the pet's half size in from the rail
local function fencePoint(rel: Vector3, half: number, off: number?): (number, number)
	local m = math.max(1.2, half)
	if off and off ~= 0 then -- side by side along the fence nearest the player, so mates that greet do not stack
		rel += if math.abs(rel.X) > PEN.HalfX then Vector3.new(0, 0, off) else Vector3.new(off, 0, 0)
	end
	m = math.min(m, PEN.HalfX) -- a giant comes as near as the pen lets it
	return math.clamp(rel.X, -PEN.HalfX + m, PEN.HalfX - m), math.clamp(rel.Z, PEN.FrontZ + m, PEN.BackZ - m)
end

-- a place along the fence for this pet among the mates already greeting or shadowing (0, +1, -1, +2, ... spaces)
local function fenceSlot(d: any, c: any, now: number, k: number): number
	local n = 0
	for _, m in c.mates or {} do
		if m ~= d and m.pl and (now - m.pl.greetT < 8 or now - (m.pl.shadowT or -99) < 8) then
			n += 1
		end
	end
	return (if n % 2 == 0 then 1 else -1) * math.ceil(n / 2) * 2.4 * k
end

-- two play-mates (the T2 board): spot, bow, chase, tumble on one clock; both leave their walk for it. The chase runs round
-- the point between them, the friend ahead and the leader closing in, and ends nose to nose
local SPOT, BOW, CHASE = 0.8, 1.8, 3.8
local function startPlay(d: any, m: any, now: number)
	local k = math.max(d.life.k, m.life.k)
	local half = math.max(d.walk.half or 1, m.walk.half or 1)
	local midZ, halfZ = (PEN.FrontZ + PEN.BackZ) / 2, (PEN.BackZ - PEN.FrontZ) / 2
	local R = math.min(2.7 * k, PEN.HalfX - 0.5 * half, halfZ - 0.5 * half)
	local lx, lz = math.max(0, PEN.HalfX - 0.4 * half - R), math.max(0, halfZ - 0.4 * half - R)
	local cx, cz = math.clamp((d.x + m.x) / 2, -lx, lx), math.clamp((d.z + m.z) / 2, midZ - lz, midZ + lz)
	local function polar(o: any): any
		return { x = o.x, z = o.z, a = math.atan2(o.z - cz, o.x - cx), r = math.sqrt((o.x - cx) ^ 2 + (o.z - cz) ^ 2) }
	end
	local lead, mate = polar(d), polar(m)
	local gap = (mate.a - lead.a) % (2 * math.pi) -- how far the friend is ahead, the short way round
	local dir = if gap <= math.pi then 1 else -1
	gap = if dir == 1 then gap else 2 * math.pi - gap
	mate.sweep = 1.5 * math.pi
	lead.sweep = mate.sweep + gap - math.min(gap, 1.2)
	local far = mate.a + dir * mate.sweep
	local near = 0.45 * ((d.walk.half or 1) + (m.walk.half or 1))
	mate.ex, mate.ez = cx + math.cos(far) * near, cz + math.sin(far) * near
	lead.ex, lead.ez = cx - math.cos(far) * near, cz - math.sin(far) * near
	local S = { t0 = now, cx = cx, cz = cz, R = R, dir = dir, lead = lead, mate = mate, d = d, m = m }
	m.pl.play = S
	start(m.pl, { "mate" }, now)
	return S
end
local function playAt(S: any, who: any, t: number): (number, number)
	if t <= BOW then
		return who.x, who.z
	end
	local u = clamp((t - BOW) / (CHASE - BOW))
	local a, r = who.a + S.dir * who.sweep * PenWalk.Ease(u), lerp(who.r, S.R, sm(u / 0.2))
	local e = sm(span(u, 0.8, 1))
	return lerp(S.cx + math.cos(a) * r, who.ex, e), lerp(S.cz + math.sin(a) * r, who.ez, e)
end

-- c: { hrp, place (CFrame of the pet now), mates (other displays of the plot), inView, sfx, shake, reduced }
function PetPenLife.Step(d: any, dt: number, now: number, c: any): (number, number, number?)
	local a, L, w = d.life, d.pl, d.walk
	if not a or not L then
		return 0, 0, nil
	end
	a:Begin()
	a.eyesLit = false
	local dd = a.d
	local tier, col = L.tier, L.col
	local place: CFrame = c.place
	local k = a.k
	local head: BasePart? = L.head
	local root = d.rig.model.PrimaryPart
	if c.reduced then -- Reduced Motion: breath and blinks only
		dd.micro = 0
		a:Update(dt)
		L.ox, L.oz = L.ox * 0.9, L.oz * 0.9
		return L.ox, L.oz, nil
	end
	if (tier == 4 or L.rarity == "Ascended") and not d.rig.model:GetAttribute("GameHeight") then -- a creature stands on its own feet
		V.levitate(a, 0.25 / a.H) -- they float a quarter stud over the grass; the acts below lift them higher
	end
	-- the player, in the pet's board frame and plot-local
	local hrp: BasePart? = c.hrp
	local pd, rel = math.huge, Vector3.zero
	local px, py, pz = 0, 0, 0
	if hrp then
		pd = (hrp.Position - place.Position).Magnitude
		rel = d.frame:PointToObjectSpace(hrp.Position)
		px, py, pz = a:Board(place:PointToObjectSpace(hrp.Position + Vector3.new(0, 1.5, 0)))
	end
	local inside = math.abs(rel.X) < PEN.HalfX and rel.Z > PEN.FrontZ and rel.Z < PEN.BackZ
	local brain = L.brain
	c.duck = if brain.pinUntil and now < brain.pinUntil then 0.5 else 1 -- near a Secret the others are quieter
	-- neighbours' answers (set by the pet they react to)
	if brain.lookUntil and now < brain.lookUntil and brain.lookAt then
		local bx, by, bz = a:Board(place:PointToObjectSpace(brain.lookAt))
		V.look(a, bx, by, bz, brain.lookSpeed or 1.4)
	end
	if brain.flinchT and now - brain.flinchT < 0.5 then
		local f = 1 - (now - brain.flinchT) / 0.5
		dd.sq, dd.back, dd.y, dd.micro = 1 - 0.16 * f, f, 0.35 * bump(1 - f), 0
	end
	if brain.bowUntil and now < brain.bowUntil then
		dd.hp = -16
	end
	if brain.pinUntil and now < brain.pinUntil then
		dd.back = math.max(dd.back, 0.7)
	end
	if brain.blessT and now - brain.blessT < 2.5 then
		if now - brain.blessT < 0.5 then
			V.happy(a, (now - brain.blessT) / 0.5, 0.5)
		end
		L.moteT -= dt
		if L.moteT <= 0 then
			L.moteT = 0.25
			emit("mote", place.Position + Vector3.new(0, 1, 0), 1, brain.blessCol or col, k)
		end
	end
	-- pick this rest's act (the same for every client: the slot and the seed decide)
	local moving = w.moving and w.walked < w.dist - 0.01 -- it arrives before its move slot is over: the rest starts there
	local resting = not moving
	if L.act == "" and L.travel <= 0 then
		if tier == 1 and hrp and pd < 40 and not inside and now - L.greetT > 20 and (c.inView or false) then
			L.off = fenceSlot(d, c, now, k)
			L.greetT = now
			if w.free then
				L.fx, L.fz = fencePoint(rel, w.half or 1, L.off)
				start(L, { "notice", "run", "greet", "back" }, now) -- fx, fz: where the run goes
			else -- a full pen: it greets from its place
				L.fx, L.fz = d.x, d.z
				start(L, { "notice", "greet", "back" }, now)
			end
		elseif tier == 4 and hrp and pd < 25 and now - L.noticeT > 15 then
			L.noticeT = now
			start(L, { "notice4" }, now)
		elseif tier == 5 and hrp and pd > 28 and pd < 70 and now - L.farT > 12 then
			L.farT = now
			start(L, { "far" }, now)
		elseif tier == 5 and w.free and hrp and pd < 26 and not inside and now - (L.shadowT or -99) > 15 and (hrp.AssemblyLinearVelocity * Vector3.new(1, 0, 1)).Magnitude > 6 then
			L.off = fenceSlot(d, c, now, k)
			L.shadowT = now
			if L.rarity == "Secret" then
				start(L, { "blink", "shadow", "slowblink" }, now)
			else -- the others come all the way on foot
				L.fx, L.fz, L.travel = d.x, d.z, 1
				start(L, { "shadow", "slowblink" }, now)
			end
		elseif tier == 5 and hrp and pd < 30 and not L.drained and not draining and c.inView and not d.rig.show then
			L.drained = true
			start(L, { "setpiece" }, now)
		elseif d.rig.show and not d.rig.move.on and (gloryUntil[d.plot] or 0) < now and not (moving and w.lift > 0)
			and (hrp and pd < 26 + (w.half or 1) and not L.drained or L.slot ~= w.n and w.u > 0.4 and w.u < 2 and PenWalk.Glory(w)) then
			L.drained, L.slot = L.drained or pd < 60, w.n
			gloryUntil[d.plot] = now + d.rig.show.move.Time
			stay(d, L)
			start(L, { "glory", "back" }, now)
			L.dur = d.rig.show.move.Time
		elseif resting and w.u > 0.4 and w.u < PenWalk.SLOT - 2.5 and (L.slot ~= w.n or (tier <= 2 and L.again ~= w.n and not w.home and now - L.ended > 0.8)) then
			local again = L.slot == w.n -- a Pal or a Show-off fits two acts in a rest
			L.slot, L.again = w.n, if again then w.n else L.again
			local move = d.rig.move
			if w.home and not d.rig.show then
				start(L, { SLEEP[tier] }, now)
			elseif move and w.u < PenWalk.SLOT - move.move.Time - 0.4 and PenWalk.Rnd(w.seed, w.n, 14) < 0.4 then
				start(L, { "move" }, now) -- the same rests for every client
				L.dur = move.move.Time + 0.15
			else
				local list = if d.rig.show then CALM else RESTS[tier]
				local pick = list[1 + math.floor(PenWalk.Rnd(w.seed, w.n, if again then 12 else 11) * #list) % #list]
				if pick[1] == "blink" and not w.free then
					pick = { "still", "slowblink" }
				elseif pick[1] == "torock" then
					local giant = (w.half or 1) > GIANT
					if rockAt[d.plot] and not rocks[d.plot] then
						rockUp(d)
					end
					local r = rocks[d.plot]
					if not giant and (not r or not w.free or r.by and r.by ~= d) or sigCount >= 2 or not c.inView or d.rig.gait.air > 0.1 then
						pick = { "pose" } -- the hub's signature cap: two at a time, in view only; one pet on a rock
					elseif giant then
						L.from = { x = d.x, z = d.z, top = 0 }
						pick = { "pose", "windup", "leap", "land", "proud3" }
					else
						r.by, L.from = d, r
						L.sx, L.sz = d.x, d.z
						local ox, oz = -r.cx, (PEN.FrontZ + PEN.BackZ) / 2 - r.cz -- from the rock toward the pen's middle
						local m, far = math.sqrt(ox * ox + oz * oz), r.r + 0.6 * (w.half or 1)
						L.gx, L.gz = r.cx + ox / m * far, r.cz + oz / m * far
					end
				elseif pick[1] == "play" then
					local mate, best = nil, 14
					for _, m in if w.free then c.mates or {} else {} do
						if m.pl and m.walk.free and m.lifeOn and m.pl.tier <= 2 and m.pl.act == "" and m.pl.travel <= 0 and not m.walk.home and m.rig.gait.air < 0.1
							and math.max(w.half or 1, m.walk.half or 1) <= GIANT then
							local far = math.sqrt((m.x - d.x) ^ 2 + (m.z - d.z) ^ 2)
							if far < best then
								mate, best = m, far
							end
						end
					end
					if mate and d.rig.gait.air < 0.1 then
						L.play = startPlay(d, mate, now)
					else
						pick = { "shake" }
					end
				end
				if pick[1] == "bless" and (blessing[d.plot] or 0) > now then
					pick = { "regal" }
				end
				if pick[1] == "levitate" and move and w.u < PenWalk.SLOT - move.move.Time - 0.4 then
					pick = { "move" } -- a heavy creature does not rise into a ray of light, it shows what it can do
				end
				start(L, pick, now)
				L.dur = if pick[1] == "move" then move.move.Time + 0.15 else nil
				if pick[1] == "torock" then
					L.dur = clamp(math.sqrt((L.gx - L.sx) ^ 2 + (L.gz - L.sz) ^ 2) / (w.runSpeed or 8), 0.6, 2.4)
				end
			end
		end
	end
	if hrp and pd > 60 then
		L.drained = false -- a new visit
	end
	showOver(d, false)
	-- the act
	local act = L.act
	local face: number? = nil
	if act ~= "" then
		local dur = L.dur or DUR[act] or 1
		if (act == "sleep" or act == "nap" or act == "sleep3" or act == "sleep4" or act == "sleep5") then
			dur = math.max(1, PenWalk.SLOT * (if w.n % 2 == 0 then 2 else 1) - w.u - 0.3 + (now - L.at)) -- to the end of the rest slot
		end
		local t = now - L.at
		local u = t / dur
		local prevU = (t - dt) / dur
		local function cross(x: number): boolean
			return prevU < x and u >= x
		end
		if u >= 1 or (moving and not AWAY[act] and L.travel <= 0 and not (act == "move" and w.lift > 0)) then
			local nxt = table.remove(L.queue, 1)
			L.dur = nil
			if nxt and u >= 1 then
				L.act, L.at = nxt, now
				if nxt == "back" then -- its walk went on meanwhile
					L.base = nil
					L.dur = math.max(DUR.back, math.sqrt((w.x - (L.fx or w.x)) ^ 2 + (w.z - (L.fz or w.z)) ^ 2) / (1.2 * (w.speed or 4)))
				end
			else
				L.act, L.ended, L.play, L.heap = "", now, nil, nil
				table.clear(L.queue)
				quiet(L)
				local r = rocks[d.plot]
				if r and r.by == d then
					r.by = nil
				end
			end
			act = L.act
			t, u, prevU = 0, 0, -1
		end
		if act == "move" then
			dd.micro, dd.hy, dd.hp = 0, 0, 0
			if prevU <= 0 then
				d.rig.move:Play(L.tapped)
				L.tapped = nil
			end
			face = if hrp and pd < 40 then math.atan2(d.x - rel.X, d.z - rel.Z) else L.lastFace
		elseif act == "glory" then
			local show = d.rig.show
			dd.micro, dd.hy, dd.hp, dd.lid = 0, 0, 0, 0
			if prevU <= 0 then
				L.move, d.rig.move = d.rig.move, show
				show:Play()
			end
			face = if hrp and pd < 60 then math.atan2(d.x - rel.X, d.z - rel.Z) else 0
			for _, at in show.move.Answers do -- the light under it, and all the others of the pen
				if t >= at and t - dt < at then
					TierAura.Flourish(d.rig.model)
				end
			end
			for _, m in c.mates or {} do
				local b = m.pl and m.pl.brain
				if b then
					b.lookAt, b.lookUntil, b.lookSpeed = place.Position + Vector3.new(0, a.H * k * 0.7, 0), now + 0.3, 1.2
				end
			end
		elseif act == "notice" then
			V.notice(a, u, px, py, pz, 0.25)
			if cross(0.15) and head then
				overHead(head, "bang", 0.6, 0.3, 1.2 * k, 1.6 * k)
				sfx(c, "PetGreet", 0.3, root)
			end
		elseif act == "run" then
			L.travel = PenWalk.Ease(u)
			face = math.atan2(w.x - (L.fx or w.x), w.z - (L.fz or w.z))
			V.look(a, px, py, pz, 1.6)
			dd.back, dd.tp = 0.6, 20
			V.wag(a, 18, 4)
		elseif act == "greet" then
			L.travel = 1
			face = math.atan2((L.fx or 0) - rel.X, (L.fz or 0) - rel.Z)
			if PetLife.Legged(a) then
				dd.rear = 0.62 * hold(u, 0.04, 0.85, 0.15)
			else
				V.hop(a, (u * 2.2) % 1, 0.4)
			end
			V.look(a, px, py, pz, 1.5)
			V.wag(a, 30, 5)
			dd.perk = 1
			if (cross(0.3) or cross(0.62)) and head then
				overHead(head, "heart", 1.2, 1.4 * k, 0.6 * k + 0.4, 1.2 * k)
			end
			if cross(0.1) then
				sfx(c, "PetGreet", 0.35, root)
			end
			if L.rarity == "Uncommon" and cross(0.35) then
				emit("spark", place.Position + Vector3.new(0, a.H * k, 0), 7, GREEN, k)
			end
		elseif act == "back" then
			L.travel = 1 - PenWalk.Ease(u)
			V.look(a, px, py, pz, 1.4)
			dd.tp = 12
		elseif act == "sniff" then
			V.sniff(a, u, t)
		elseif act == "groom" then
			local s = hold(u, 0.05, 0.92, 0.15)
			V.sit(a, s)
			if PetLife.Legged(a) then
				dd.leg.FL, dd.leg.kFL = 55 * s, 40 * s
			end
			dd.hp, dd.hy, dd.lid, dd.micro = -30 * s, 14 * s, 0.5 * s, 0
			dd.hpAdd = 6 * math.sin(t * 5 * math.pi * 2) * s
			if a.fam == "bird" then
				dd.hy, dd.wl = 70 * s, 30 * s
			end
		elseif act == "sleep" or act == "nap" or act == "sleep3" or act == "sleep4" or act == "sleep5" then
			local lead = 0
			if act == "sleep" then
				lead = 0.5
				dd.ry = 360 * E.io(t / 0.5) -- circles once in the nest
			elseif act == "nap" then -- a friend sleeps near: it lies down against it
				if not L.heap then
					for _, m in c.mates or {} do
						if w.free and m.pl and m.lifeOn and m.pl.tier <= 2 and (m.pl.act == "sleep" or m.pl.act == "nap") and not (m.pl.heap and m.pl.heap.m)
							and (w.half or 1) <= GIANT and (m.x - d.x) ^ 2 + (m.z - d.z) ^ 2 < 200 and m.walk.u < PenWalk.SLOT - 3 then
							L.heap = { m = m }
							L.fx, L.fz = m.x - math.sign(m.x) * 0.75 * ((w.half or 1) + (m.walk.half or 1)), m.z + 0.6 * k
							break
						end
					end
					L.heap = L.heap or {}
				end
				if L.heap.m then
					lead = 1.4
					L.travel = PenWalk.Ease(t / lead)
					face = if t < lead then math.atan2(d.x - L.fx, d.z - L.fz) else nil
				end
			end
			local su = clamp((t - lead) / 1.2)
			V.sleep(a, su, if act == "sleep5" then 10 elseif act == "nap" and L.heap.m then 40 else 30, act == "sleep5")
			if act == "sleep3" then
				dd.fold, dd.wing = sm(t / 0.6), 0
				L.moteT -= dt
				if L.moteT <= 0 then
					L.moteT = 0.35
					emit("ember", place.Position + Vector3.new(0, 0.5 * k, 0), 1, Color3.fromRGB(255, 140, 60), k)
				end
			elseif act == "sleep4" then
				dd.aY = -0.55 * sm(t / 0.6)
				if not L.acc then
					L.acc = {}
					for i, e in d.rig.life do
						local q = d.rig.parts[i]
						if (e.kind == "acc" or e.kind == "orb") and q:IsA("MeshPart") then
							table.insert(L.acc, { p = q, tex = q.TextureID, col = q.Color })
						end
					end
				end
				dimAcc(L, sm(t / 0.6))
			elseif act == "sleep5" and hrp then
				local yaw = a:Aim(px, py, pz)
				dd.hy = clamp(yaw, -40, 40) * 0.6 -- the open eye follows you
			end
			L.zT -= dt
			if t > lead + 0.8 and L.zT <= 0 and head then
				L.zT = if act == "sleep" then 0.8 else 0.9
				overHead(head, "z", 2.2, 1.8 * k, 0.7 * a.H * k * 0.5 + 0.5, 0.9 * k)
			end
		elseif act == "shake" then
			V.shake(a, u, t, 10, 9)
		elseif act == "play" or act == "mate" then
			local S = L.play
			local me, other = if act == "play" then S.lead else S.mate, if act == "play" then S.m else S.d
			t = now - S.t0
			L.fx, L.fz = playAt(S, me, t)
			L.travel = 1
			local ox, oy, oz = a:Board(place:PointToObjectSpace(d.frame * Vector3.new(other.x, 0.7 * a.H * k, other.z)))
			local toward = math.atan2(d.x - other.x, d.z - other.z)
			face = toward
			if t < SPOT then -- the leader spots its friend, the friend looks back
				face = if act == "play" then nil else face
				if act == "play" then
					V.notice(a, t / SPOT, ox, oy, oz, 0.5)
				else
					V.look(a, ox, oy, oz, 1.4)
				end
				if act == "play" and prevU < 0 then
					sfx(c, "PetGreet", 0.3, root)
				end
			elseif t < BOW then
				local v = if act == "play" then span(t, SPOT, BOW) else span(t, SPOT + 0.25, BOW)
				if v > 0 then
					V.playBow(a, v, t)
				end
				V.look(a, ox, oy, oz, 2)
			elseif t < CHASE then
				local nx, nz = playAt(S, me, t + 0.04)
				if (nx - L.fx) ^ 2 + (nz - L.fz) ^ 2 > 1e-4 then
					face = math.atan2(L.fx - nx, L.fz - nz)
				end
				dd.back = 0.5
				V.wag(a, 24, 5)
				if act == "play" then
					V.look(a, ox, oy, oz, 2)
				end
			else
				local v = (t - CHASE) / 1.2
				V.tumble(a, if act == "play" then v / 0.8 else (v - 0.08) / 0.8)
				if act == "play" and (t - dt - CHASE) / 0.96 < 0.12 and v / 0.8 >= 0.12 then
					local mid = d.frame * Vector3.new((d.x + other.x) / 2, 0, (d.z + other.z) / 2)
					emit("spark", mid + Vector3.new(0, 1.2 * k, 0), 9, col, k)
					sfx(c, "BodyThud", 0.25, root)
				end
			end
		elseif act == "trick" then
			local wu = span(u, 0.1, 1)
			if hrp then
				V.look(a, px, py, pz, 2)
				face = if pd < 40 then math.atan2(d.x - rel.X, d.z - rel.Z) else nil
			end
			local air = V.spinHop(a, wu, 1.1)
			trails(d, L, air and L.rarity == "Epic")
			if cross(0.1 + 0.9 * 0.55) then
				emit("spark", place.Position + Vector3.new(0, (a.H + 0.5) * k, 0), 8, col, k)
				sfx(c, "RingChime", 0.25, root)
			end
			if cross(0.1 + 0.9 * 0.2) then
				sfx(c, "Whirl", 0.3, root)
			end
			if cross(0.1 + 0.9 * 0.8) then
				emit("dust", place.Position, 6, DUST, k)
			end
		elseif act == "proud" then
			if hrp then
				V.look(a, px, py, pz, 1.4)
			end
			dd.tilt = 12
			V.wag(a, 20, 3)
			if cross(0.05) then
				sfx(c, "PetGreet", 0.3, root)
			end
		elseif act == "torock" then
			L.travel = 1
			L.fx, L.fz = lerp(L.sx, L.gx, PenWalk.Ease(u)), lerp(L.sz, L.gz, PenWalk.Ease(u))
			face = math.atan2(L.sx - L.gx, L.sz - L.gz)
			dd.tp = 6
		elseif act == "perch" then -- the hop onto the rock
			local r, W = rocks[d.plot], span(u, 0.05, 0.85)
			L.travel = 1
			L.fx, L.fz = lerp(L.gx, r.x, E.io(W)), lerp(L.gz, r.z, E.io(W))
			face = math.atan2(L.gx - r.x, L.gz - r.z)
			V.hop(a, W, 1.6)
			dd.y += r.top / k * E.io(span(W, 0.2, 0.8))
			if cross(0.05 + 0.8 * 0.8) then
				emit("dust", place.Position, 8, DUST, k)
				sfx(c, "BodyThud", 0.3, root)
			end
		elseif act == "pose" or act == "windup" then
			local r = rocks[d.plot]
			if r and r.by == d then
				L.fx, L.fz, L.travel = r.x, r.z, 1
				dd.y = r.top / k
			end
			face = math.atan2(d.x, d.z - PEN.FrontZ) -- out over the front fence
		end
		if act == "pose" then
			V.proud(a, hold(u, 0, 1.2, 0.25), -25)
			dd.wing = 18
			if math.random() < dt * 12 then -- the wind goes past it
				emit("wind", place.Position + d.frame:VectorToWorldSpace(Vector3.new(2, 1 + 2 * math.random(), 1 - 2 * math.random())) * k, 1, Color3.new(1, 1, 1), k)
			end
		elseif act == "windup" then
			local wv = sm(u / 0.6)
			dd.sq, dd.bp, dd.hp, dd.wing, dd.back = 1 - 0.14 * wv, 8 * wv, -10 * wv, -34 * wv, 0.6 * wv
			dd.ty = 24 * math.sin(t * 10) * wv
			if cross(0.02) then
				sfx(c, "Charge", 0.25, root)
			end
			if cross(0.02) and c.mates then
				for _, m in c.mates do
					if m.pl then
						m.pl.brain.lookAt, m.pl.brain.lookUntil, m.pl.brain.lookSpeed = place.Position + Vector3.new(0, a.H * k * 0.7, 0), now + 3.6, 1.2
					end
				end
			end
		elseif act == "leap" then -- from the rock (a giant: up from where it stands) to its place
			local r, mx, mz = L.from, w.x, w.z
			if prevU < 0 and r.top == 0 then
				r.x, r.z = d.x, d.z
			end
			L.travel = 1
			L.fx, L.fz = lerp(r.x, mx, E.io(u)), lerp(r.z, mz, E.io(u))
			face = if math.abs(r.x - mx) + math.abs(r.z - mz) > 2 then math.atan2(r.x - mx, r.z - mz) else 0
			dd.y = lerp(r.top / k, 0, u) + math.min(3.6, 14 / k) * bump(u)
			dd.flap, dd.flapHz, dd.wing, dd.back, dd.tp, dd.micro = 50, 5, 10, 0.8, 25, 0
			trails(d, L, true)
			if cross(0.04) or cross(0.28) or cross(0.52) or cross(0.76) then
				sfx(c, "WingFlapBig", 0.3, root)
			end
			if math.random() < dt * 20 then
				emit("spark", place.Position + Vector3.new(0, (dd.y + 1.5) * k, 0), 1, Color3.fromRGB(159, 232, 255), k)
			end
		elseif act == "land" then
			L.travel = 1
			face = L.lastFace
			dd.sq, dd.wing = if u < 0.25 then 0.78 else 1, -10
			trails(d, L, false)
			if cross(0.02) then
				emit("dust", place.Position, 12, DUST, k)
				sfx(c, "BodyThud", 0.5, root)
				if c.shake and c.camPos and (c.camPos - place.Position).Magnitude < 40 then
					c.shake(0.3, 0.3)
				end
				if c.mates then
					for _, m in c.mates do
						if m.pl then
							m.pl.brain.flinchT = now
						end
					end
				end
			end
		elseif act == "proud3" then
			L.travel = 1
			face = if hrp and pd < 40 then math.atan2(d.x - rel.X, d.z - rel.Z) else L.lastFace
			local h = hold(u, 0, 1.2, 0.2)
			V.proud(a, h, 20)
			if cross(0.02) then
				sfx(c, "RingChime", 0.2, root)
				if not L.hl then
					local hl = Instance.new("Highlight")
					hl.FillTransparency, hl.OutlineColor, hl.DepthMode = 1, col, Enum.HighlightDepthMode.Occluded
					hl.Adornee = d.rig.model
					hl.Parent = d.rig.model
					L.hl = hl
				end
				L.hl.Enabled = true
			end
			if L.hl then
				L.hl.OutlineTransparency = 1 - h
			end
		elseif act == "bless" then
			-- the nearest lower pen mate gets the blessing: the accessory leans to it, a Beam, a hop, sparkles, an aura
			local mate, best = L.blessed, math.huge
			if cross(0) or prevU < 0 then
				mate = nil
				for _, m in c.mates or {} do
					local far = (m.x - d.x) ^ 2 + (m.z - d.z) ^ 2
					if m.pl and m.lifeOn and m.pl.tier < 4 and far < best then
						mate, best = m, far
					end
				end
				L.blessed = mate
			end
			if mate and not mate.pl then
				mate = nil
			end
			if mate and mate.rig.model.PrimaryPart then
				local mpos = mate.rig.model.PrimaryPart.Position
				local mp = d.frame:PointToObjectSpace(mpos)
				face = math.atan2(d.x - mp.X, d.z - mp.Z)
				local bx, by, bz = a:Board(place:PointToObjectSpace(mpos + Vector3.new(0, 1, 0)))
				V.look(a, bx, by, bz, 1.2)
				dd.aZ = 18 * hold(u, 0.1, 0.8)
				if cross(0.02) then
					blessing[d.plot] = now + 6
				end
				if u > 0.3 and u < 0.72 then
					local acc = d.rig.model:FindFirstChild("Halo", true) or head
					if not L.beam and acc then
						local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
						a0.Parent, a1.Parent = acc, mate.rig.model.PrimaryPart
						a1.Position = Vector3.new(0, 1, 0)
						local b = Instance.new("Beam")
						b.Attachment0, b.Attachment1 = a0, a1
						b.Color, b.LightEmission, b.Width0, b.Width1, b.FaceCamera = ColorSequence.new(col), 1, 0.35 * k, 0.2 * k, true
						b.Texture, b.TextureSpeed = tex("vfx_godray"), 2 -- vfx_beam_soft is painted the other way: hard sides on a beam
						b.CurveSize0, b.CurveSize1 = 2 * k, -1 * k
						b.Parent = acc
						L.beam = b
						L.beamA = { a0, a1 }
					end
					if L.beam then
						L.beam.Transparency = NumberSequence.new(1 - 0.85 * span(u, 0.3, 0.45))
					end
				elseif L.beam then
					L.beam:Destroy()
					for _, x in L.beamA do
						x:Destroy()
					end
					L.beam, L.beamA = nil, nil
				end
				if cross(0.68) then
					mate.pl.brain.blessT, mate.pl.brain.blessCol = now, col
					mate.pl.brain.lookAt, mate.pl.brain.lookUntil = place.Position + Vector3.new(0, a.H * k * 0.7, 0), now + 1.5
					emit("spark", mpos + Vector3.new(0, 1.6, 0), 8, col, k)
					sfx(c, "WakeChime", 0.3, root)
				end
			end
		elseif act == "notice4" then
			-- the halo turns first: it tips toward the player 0.3 s before the head moves
			dd.aX, dd.aY = 22 * hold(u, 0.02, 0.6, 0.1), -0.15 * bump(span(u, 0, 0.4))
			if u > 0.3 then
				V.look(a, px, py, pz, 1.4, 0.35)
			end
			if cross(0.05) then
				sfx(c, "RingChime", 0.15, root)
			end
		elseif act == "levitate" or act == "show" or act == "descend" then
			local h0, h1 = 0.25 / a.H, 1.6 / a.H
			local lev = if act == "levitate" then lerp(h0, h1, E.io(u)) elseif act == "show" then h1 else lerp(h1, h0, E.io(u))
			V.levitate(a, lev)
			if hrp then
				V.look(a, px, py, pz, 0.8)
			end
			local shaft = if act == "levitate" then E.out(u) elseif act == "show" then 1 else 1 - u
			if not L.shaft then -- one part, one Beam with soft edges that ends before its top
				local s, a0, a1, b = anchor(Vector3.new(0.2, 0.2, 0.2)), Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
				a1.Position = Vector3.new(0, math.min(14 * k, 60), 0)
				b.Attachment0, b.Attachment1, b.FaceCamera, b.Segments = a0, a1, true, 1
				b.Width0, b.Width1, b.Texture = 2.4 * k, 3 * k, tex("vfx_godray") -- vfx_beam_soft is painted the other way: hard sides on a beam
				b.Color, b.LightEmission, b.LightInfluence = ColorSequence.new(col), 0.3, 0 -- in the bright pen added light is only white
				b.ZOffset = -3 * k -- behind the pet and its name
				a0.Parent, a1.Parent, b.Parent = s, s, s
				L.shaft = { p = s, b = b }
			end
			L.shaft.p.CFrame = CFrame.new(place.Position)
			L.shaft.b.Enabled = shaft > 0.02
			L.shaft.b.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1 - 0.5 * shaft), NumberSequenceKeypoint.new(0.5, 1 - 0.35 * shaft), NumberSequenceKeypoint.new(1, 1) })
			if act == "levitate" and cross(0.05) then
				sfx(c, "WakeChime", 0.25, root)
			elseif act == "show" then
				local wu = span(u, 0.05, 0.9)
				dd.aFlip = 360 * E.io(span(wu, 0.05, 0.55))
				dd.aY = 0.6 * bump(span(wu, 0, 0.55))
				dd.aSpin = 22 + 320 * bump(span(wu, 0, 0.7))
				dd.orbit = 40 + 400 * bump(span(wu, 0, 0.8))
				if cross(0.05 + 0.85 * 0.55) then
					emit("spark", place.Position + Vector3.new(0, (a.y + a.H) * k, 0), 12, col, k)
					sfx(c, "RingChime", 0.3, root)
				end
			end
		elseif act == "regal" then
			V.sit(a, hold(u, 0, 1.2, 0.2))
			dd.hp, dd.lid = 12, 0.3
			if hrp then
				V.look(a, px, py, pz, 0.8, nil, 8)
			end
			if cross(0.4) and c.mates then
				for _, m in c.mates do
					if m.pl then
						m.pl.brain.bowUntil = now + 0.8
						m.pl.brain.lookAt, m.pl.brain.lookUntil = place.Position + Vector3.new(0, a.H * k * 0.7, 0), now + 0.8
					end
				end
			end
		elseif act == "still" then
			dd.hy, dd.hp, dd.look = 0, -4, 0.5
		elseif act == "far" then
			V.look(a, px, py, pz, 0.45)
			dd.tails = 0
		elseif act == "blink" then
			-- two blink-steps of 5 studs: thin out, gone, there; a teal afterimage where it stood
			local half = if u < 0.5 then 1 else 2
			local wv = (u - (half - 1) * 0.5) / 0.5
			local out, bk = span(wv, 0.35, 0.5), span(wv, 0.5, 0.65)
			dd.sx = if wv < 0.5 then 1 - 0.9 * out else 0.1 + 0.9 * bk
			dd.sq = if wv < 0.5 then 1 + 0.3 * out else 1.3 - 0.3 * bk
			dd.alpha = if wv < 0.5 then 1 - out else bk
			if cross((half - 1) * 0.5 + 0.25) then -- 5 studs toward the player each; on its way to walk beside you, half the way to the fence
				ghost(d, L)
				local at = if hrp then rel else d.frame:PointToObjectSpace((place * CFrame.new(0, 0, -12 * k)).Position)
				local gx, gz = fencePoint(at, w.half or 1, if L.queue[1] == "shadow" then L.off else nil)
				local dx, dz = gx - d.x, gz - d.z
				local m = math.max(0.01, math.sqrt(dx * dx + dz * dz))
				local far = if L.queue[1] == "shadow" then m / (3 - half) else math.min(m, 5 * k)
				L.fx, L.fz, L.travel = d.x + dx / m * far, d.z + dz / m * far, 1
			end
			if hrp then
				V.look(a, px, py, pz, 1)
				face = math.atan2(d.x - rel.X, d.z - rel.Z)
			end
		elseif act == "shadow" then
			-- it walks along the fence beside the player who walks past, no faster than it can run
			if L.travel < 1 then
				L.fx, L.fz, L.travel = d.x, d.z, 1
			end
			local gx, gz = fencePoint(rel, w.half or 1, L.off)
			local dx, dz = gx - L.fx, gz - L.fz
			local m = math.sqrt(dx * dx + dz * dz)
			if m > 0.05 then
				local far = math.min(m, (w.runSpeed or 8) * dt)
				L.fx += dx / m * far
				L.fz += dz / m * far
			end
			if m > 0.8 then
				face = math.atan2(-dx, -dz)
			elseif hrp then
				face = math.atan2(d.x - rel.X, d.z - rel.Z)
			end
			if hrp then
				V.look(a, px, py, pz, 1.2)
			end
		elseif act == "slowblink" then
			if hrp then
				V.look(a, px, py, pz, 1)
				face = if L.travel >= 1 then math.atan2(d.x - rel.X, d.z - rel.Z) else nil
			end
			V.slowBlink(a, span(u, 0.1, 0.9))
		elseif act == "setpiece" then
			local dv = hold(u, 0.08, 0.9, 0.18)
			dd.tails, dd.y, dd.lid = 0.4 + 0.6 * dv, 0.5 * dv, 0
			if hrp then
				V.look(a, px, py, pz, 1)
			end
			a.eyesLit = true -- the glows hang on its hidden lids
			if not L.eyes then -- its eyes glow
				L.eyes = {}
				for _, nm in { "LidL", "LidR" } do
					local lid = d.rig.model:FindFirstChild(nm, true)
					if lid and lid:IsA("BasePart") then
						local g = Instance.new("BillboardGui")
						g.Size, g.LightInfluence, g.Adornee = UDim2.fromScale(0.8 * k, 0.8 * k), 0, lid
						g.StudsOffset = Vector3.new(0, 0, 0.25 * k)
						local im = Instance.new("ImageLabel")
						im.BackgroundTransparency, im.Size, im.Image, im.ImageColor3 = 1, UDim2.fromScale(1, 1), tex("vfx_glow"), TEAL
						im.Parent = g
						g.Parent = host()
						table.insert(L.eyes, g)
					end
				end
			end
			for _, g in L.eyes do
				local im = g:FindFirstChildOfClass("ImageLabel") :: ImageLabel
				g.Enabled, im.ImageTransparency = true, 1 - 0.9 * dv
			end
			if cross(0.02) then
				drain()
				sfx(c, AWE.sfx, 0.2, root)
				for _, m in c.mates or {} do
					if m.pl then
						m.pl.brain.lookAt, m.pl.brain.lookUntil = place.Position + Vector3.new(0, a.H * k * 0.7, 0), now + 1.6
					end
				end
			end
			if math.random() < dt * 8 then
				local ang = math.random() * math.pi * 2
				emit("mote", place.Position + Vector3.new(math.cos(ang) * 3 * k, 0.3 + math.random() * 3 * k, math.sin(ang) * 3 * k), 1, TEAL, k)
			end
			if cross(0.92) then
				TierAura.Flourish(d.rig.model)
			end
		end
	end
	-- the detour: off the walk toward a fence point, a leap's landing or a blink-step's spot, and back
	local tx, tz = (L.fx or w.x) - w.x, (L.fz or w.z) - w.z
	if L.act == "" and L.travel > 0 then -- back to its walk, no faster than it can run
		L.travel = math.max(0, L.travel - dt * math.min(0.8, (w.runSpeed or 8) / math.max(0.5, math.sqrt(tx * tx + tz * tz))))
		if tier == 5 and hrp then
			V.look(a, px, py, pz, 1) -- its head stays on you
		end
	end
	local r = rocks[d.plot]
	local onRock = r ~= nil and r.by == d
	if onRock or L.act == "leap" then
		sigCountNext += 1
	end
	L.held = L.act == "leap" or (onRock and L.act ~= "torock") -- nobody shoves it off (PetVisualController's crowd)
	L.lastFace = face
	local ox, oz = tx * L.travel, tz * L.travel
	if (L.act == "" or L.act == "back") and L.travel > 0.02 and ox * ox + oz * oz > 0.04 then
		face = math.atan2(ox, oz) -- on its way back to the walk's spot
	end
	-- dust at each plant while it runs
	local moved = math.sqrt((ox - L.ox) ^ 2 + (oz - L.oz) ^ 2) + (if moving then (w.speed or 4) * dt else 0)
	L.ox, L.oz = ox, oz
	L.prints += moved
	local stride = 1.2 * k
	if L.prints > stride then
		L.prints = 0
		if L.act == "run" or (L.play and now - L.play.t0 > BOW and now - L.play.t0 < CHASE) then
			emit("dust", place.Position, 2, DUST, k)
		end
	end
	if L.act == "" then
		-- walking and resting styles per tier
		if moving then
			local bt = now % 1000
			if tier == 1 then
				dd.hy, dd.hp, dd.tp = 22 * math.sin(bt * 2.1), -6, 14
				V.wag(a, 8, 1.6)
			elseif tier == 2 then
				dd.hy, dd.tp, dd.sq = 30 * math.sin(bt * 2.6), 18, if w.halt then 1 else 1 + 0.03 * math.sin(bt * 14)
				V.wag(a, 12, 2.4)
				if w.halt then -- halfway: a quick shake
					V.shake(a, w.halt, w.halt * w.pause, 10, 9)
				end
			elseif tier == 3 then
				dd.hy, dd.tp, dd.br = 18 * math.sin(bt * 1.3), 6, 3 * math.sin(bt * 4)
			elseif tier == 4 then
				dd.hy = 15 * math.sin(bt * 1.4)
			end
		elseif hrp and pd < 20 and tier <= 4 then
			V.look(a, px, py, pz, 1) -- a rest near the player: it watches you
		end
	end
	if tier == 3 then
		dd.breathT = 4
	elseif tier == 4 then
		dd.breathT, dd.aSpin, dd.orbit = 4.4, if L.rarity == "Cosmic" then 0 else 22, 40
	elseif tier == 5 then
		dd.micro, dd.breath, dd.tails = 0.12, 0.6, math.max(dd.tails, 0.4)
		-- neighbours inside 11 studs keep their ears pinned and watch it
		if c.mates then
			for _, m in c.mates do
				if m.pl and m.rig.model.PrimaryPart and (m.rig.model.PrimaryPart.Position - place.Position).Magnitude < 11 then
					m.pl.brain.pinUntil = now + 0.3
					if L.act == "" then
						m.pl.brain.lookAt, m.pl.brain.lookUntil = place.Position + Vector3.new(0, a.H * k * 0.7, 0), now + 0.3
					end
				end
			end
		end
	end
	-- round the rock, unless it is the one that has it
	local wx, wz = 0, 0
	if r and not onRock then
		local x, z = w.x + ox + d.px - r.cx, w.z + oz + d.pz - r.cz
		local m, need = math.sqrt(x * x + z * z), r.r + 0.6 * (w.half or 1)
		if m < need then
			m = math.max(m, 0.3)
			wx, wz = x / m * (need - m), z / m * (need - m)
		end
	end
	-- a rest shows its front: three quarters to the player near it, else to the front fence, where people stand
	if moving then
		L.out = nil
	elseif not face and (L.travel <= 0 or act == "nap") then
		local near = hrp ~= nil and pd < 25
		local to = if near then math.atan2(d.x - rel.X, d.z - rel.Z) else 0
		if not L.out or (near and dd.lid < 0.5 and math.abs((to - L.out + math.pi) % (2 * math.pi) - math.pi) > 1.3) then
			L.out = to + (PenWalk.Rnd(w.seed, w.n, 13) - 0.5) * 1.5
		end
		face = L.out
	end
	local q = 1 - math.exp(-dt * 6)
	L.rx += (wx - L.rx) * q
	L.rz += (wz - L.rz) * q
	L.side = math.abs(L.rx) + math.abs(L.rz) > 0.02
	a:Update(dt)
	return ox + L.rx, oz + L.rz, face
end

return PetPenLife
