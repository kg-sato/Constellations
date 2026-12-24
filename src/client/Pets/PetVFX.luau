--!strict
-- PetVFX (S4, Wave 1): rarity reveal effects, one-shot bursts and mutation auras for PetVisualController.
-- Tiers (PetsConfig.Rarities[r].Reveal): Pop = sparkle burst + floor ring + short sun rays (REF-156); GoldBeam = gold sky
-- beam + spinning rays + rising sparkles (REF-157/158); DarkOrbit = orbiting dark-purple motes + beam + triple shockwave
-- (REF-159/160); Blackout = star burst + rotating halo + prismatic beam (REF-161/162; CutsceneClient darkens Lighting).
-- Client-only, short lifetimes, <= 40 particles per burst (Day 7, once its textures are uploaded: <= 60 for rank 1-4 and
-- 120 for rank 5+, within a 220 / 420 budget per Play), LightEmission for glow, no PointLights. Motion runs through
-- PetVFX.Step(dt), called from PetVisualController's PerfStats-wrapped Heartbeat. Delays are effect start offsets (no
-- task.delay), so Clear() can never be outlived by a stale callback. Pure on require.
-- Day 2: particles use the vfx_* sprites (UIAssetIds: star, spark, streak) instead of the default blob, the Secret halo
-- is star sprites instead of neon blocks, and Legendary+ add a radial light-streak burst.
-- Day 4: Play(model, tier, color, view, hold, rank) with `hold` (the aerial hero moment, seconds) keeps the backdrop up
-- for the whole hold and adds layers by rarity rank 1..7: sun rays that grow with rank, rising sparkles, a ring pulse
-- every 0.9 s, a star halo from Rare, orbiting motes and streaks from Epic. Held rays and halos follow the pet and
-- keep facing the camera (the hero camera orbits up to 360 degrees).
local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local okIds, UIAssetIds = pcall(function()
	return require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UIAssetIds", 5) :: ModuleScript)
end)
local function tex(name: string): string?
	return if okIds and type(UIAssetIds) == "table" then UIAssetIds[name] else nil
end
local STAR, SPARK, STREAK = tex("vfx_star4"), tex("vfx_spark"), tex("vfx_streak")
local GLOW = tex("vfx_glow")
-- Day 7 textures (tools/art/vfx_textures.py --day7, tools/vfx_upload.py). Every path that uses one checks it and keeps
-- the Day 6 effect while its id is nil, so nothing changes before the upload.
local FX = {
	burst = tex("vfx_burst_fb"), -- 4x4 flipbook fireball
	smoke = tex("vfx_smoke_fb"), -- 4x4 flipbook smoke puff
	shock = tex("vfx_shock_fb"), -- 4x4 flipbook expanding ring
	beam = tex("vfx_beam_long"), -- soft light shaft for Beams, tiles along its length
	ember = tex("vfx_ember"),
	flare = tex("vfx_flare"),
	snow = tex("vfx_snowflake"),
	curtain = tex("vfx_curtain_strip"), -- northern lights: a bright wavy hem on the left, its rays go right
}
-- Day 7 burst caps (the Day 6 cap was 40 for every tier) and a per-Play budget for the layered bursts
local CAP_LOW, CAP_HIGH = 60, 120 -- rank 1-4, rank 5+ (Legendary, Mythic, Secret)
local BUDGET_LOW, BUDGET_HIGH = 220, 420
local budget = BUDGET_LOW

local PetVFX = {}

type Effect = { t: number, dur: number, step: (u: number, t: number) -> (), parts: { Instance } }

local active: { Effect } = {}
local folder: Instance? = nil

local WHITE = Color3.fromRGB(255, 255, 255)
local GOLD = Color3.fromRGB(255, 205, 60)
local VIOLET = Color3.fromRGB(150, 60, 255)
local MAGENTA = Color3.fromRGB(255, 70, 200)
local CYAN = Color3.fromRGB(70, 230, 255)

function PetVFX.SetFolder(f: Instance)
	folder = f
end

local function host(): Instance
	return folder or workspace
end

local function anchor(cf: CFrame, size: Vector3?): Part
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Transparency = 1
	p.Size = size or Vector3.new(0.2, 0.2, 0.2)
	p.CFrame = cf
	p.Parent = host()
	return p
end

local function glowPart(shape: Enum.PartType, size: Vector3, color: Color3): Part
	local p = anchor(CFrame.new(0, -500, 0), size)
	p.Shape = shape
	p.Material = Enum.Material.Neon
	p.Color = color
	p.Transparency = 1 -- shown by the effect step
	return p
end

local function seq(a: number, b: number): NumberSequence
	return NumberSequence.new({ NumberSequenceKeypoint.new(0, a), NumberSequenceKeypoint.new(1, b) })
end

local function emitter(parent: Instance, c0: Color3, c1: Color3, size: number, speed: number, life: number, light: number): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Rate = 0
	e.Color = ColorSequence.new(c0, c1)
	e.LightEmission = light
	e.LightInfluence = 0
	e.Size = seq(size, 0)
	e.Transparency = seq(0, 0.6)
	e.Lifetime = NumberRange.new(life * 0.6, life)
	e.Speed = NumberRange.new(speed * 0.5, speed)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-120, 120)
	e.Drag = 2.5
	if SPARK then
		e.Texture = SPARK
	end
	e.Parent = parent
	return e
end

local function add(dur: number, delay: number, parts: { Instance }, step: (u: number, t: number) -> ())
	table.insert(active, { t = -delay, dur = dur, step = step, parts = parts })
end

-- builds that wait for their start offset (run from Step, dropped by Clear): the Secret set built every delayed ring up
-- front and took 1.2 ms in one frame
local pending: { { t: number, build: () -> () } } = {}
local function later(delay: number, build: () -> ())
	table.insert(pending, { t = -delay, build = build })
end

local function easeOut(u: number): number
	return 1 - (1 - u) ^ 3
end

local function flip4(e: ParticleEmitter)
	e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
end

local function take(n: number): number
	local k = math.max(0, math.min(math.floor(n), budget))
	budget -= k
	return k
end

-- Play's and Burst's cover for the call in progress: the most of the frame's height one burst may fill (nil = no cap)
local cover: number? = nil
-- the share of a burst's sizes and speeds that keeps it, `reach` studs across, inside `cover` of the frame's height at
-- `pos` (2026-12-20: in the rescue's two-shot a Legendary landing 9 studs from the lens filled the frame for 0.5 s)
local function fit(pos: Vector3, reach: number): number
	local cam = workspace.CurrentCamera
	if not cover or not cam or reach <= 0 then
		return 1
	end
	local h = 2 * (cam.CFrame.Position - pos).Magnitude * math.tan(math.rad(cam.FieldOfView) / 2)
	return math.clamp(cover * h / reach, 0.15, 1)
end

-- Day 12 (V7): one shaded, chunky layer per rarity on top of the sparkles, so every burst reads on a bright sky:
-- paper (Common, Uncommon), voxel chunks (Rare, Epic), gold stars (Legendary), lightning (Mythic), prism stars and
-- paper (Secret). Built per play (sizes follow the pet), counted against the same reveal budget.
local okKit, FXKit = pcall(function()
	return require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit", 5) :: ModuleScript) :: any
end)
local function scaled(l: any, k: number): any
	if l and l.spec.size then
		local kp = {}
		for _, p in l.spec.size.Keypoints do
			table.insert(kp, NumberSequenceKeypoint.new(p.Time, p.Value * k, p.Envelope * k))
		end
		l.spec.size = NumberSequence.new(kp)
	end
	return l
end
local function chunky(pos: Vector3, rank: number, color: Color3, k: number)
	if not okKit or not FXKit then
		return
	end
	k *= fit(pos, 20 * k) -- the stars and chunks fly out about 9 k studs (speed 18 k, drag 2)
	local Rc = FXKit.recipe
	local L
	if rank <= 2 then
		L = FXKit.layers(scaled(Rc.impact(5), k), Rc.confetti(8, color, WHITE, 16 * k))
	elseif rank == 3 then
		L = FXKit.layers(scaled(Rc.cubes(10, 16 * k, 0.7), k))
	elseif rank == 4 then
		L = FXKit.layers(scaled(Rc.cubes(14, 18 * k, 0.75), k), Rc.confetti(12, color, WHITE, 18 * k))
	elseif rank == 5 then
		L = FXKit.layers(scaled(Rc.impact(7), k), scaled(Rc.stars(16, 18 * k), k))
		FXKit.pulse(pos, GOLD, 24 * k, 0.6)
	elseif rank == 6 then
		local bolts = if FXKit.T.lightning then { n = 14, tint = "hot", spec = { tex = FXKit.T.lightning, book = "random", fps = NumberRange.new(24, 30), life = NumberRange.new(0.15, 0.3),
			size = FXKit.seq({ 2.2 * k, 2.8 * k }, 0.3), alpha = FXKit.seq({ 0, 0.3, 1 }), speed = NumberRange.new(3 * k, 9 * k), spread = Vector2.new(180, 180) } } else nil
		L = FXKit.layers(bolts, scaled(Rc.impact(7), k))
	else
		L = FXKit.layers(scaled(Rc.stars(24, 22 * k), k), Rc.confetti(12, VIOLET, CYAN, 22 * k), Rc.confetti(12, GOLD, MAGENTA, 22 * k))
		FXKit.kick(0.4, 0.5, VIOLET)
	end
	if #L == 0 then
		return
	end
	local total = 0
	for _, l in L do
		total += l.n
	end
	local allow = take(total)
	if allow <= 0 then
		return
	end
	local b = FXKit.burst(host(), "Chunky", L)
	FXKit.play(b, CFrame.new(pos), if rank == 5 then GOLD else color, allow / total)
	Debris:AddItem(b.part, 2.5)
end

-- Day 7 layered burst: a flipbook fireball behind, the star sparkles (up to `cap`), embers that drift down, and for the
-- high tiers a short flare and a wisp of smoke. Needs vfx_burst_fb and vfx_ember; returns false to fall back
local function richBurst(pos: Vector3, c0: Color3, c1: Color3, count: number, size: number, speed: number, life: number, cap: number): boolean
	local fb, em = FX.burst, FX.ember
	if not (fb and em) then
		return false
	end
	local a = anchor(CFrame.new(pos))
	local fire = emitter(a, WHITE:Lerp(c0, 0.4), c1, speed * 0.5, 0, 0.45, 1)
	fire.Texture = fb
	flip4(fire)
	fire.Size = seq(speed * 0.45, speed * 0.6) -- about the reach of the sparks after drag
	fire.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(0.6, 0.65), NumberSequenceKeypoint.new(1, 1) })
	fire.Lifetime = NumberRange.new(life * 0.45, life * 0.55)
	fire.Speed = NumberRange.new(0)
	fire.RotSpeed = NumberRange.new(-30, 30)
	fire:Emit(take(2))
	local e = emitter(a, c0, c1, size, speed, life, 1)
	if STAR then
		e.Texture = STAR
		e.Size = seq(size * 1.6, 0)
	end
	e:Emit(take(math.min(count * (if cap >= CAP_HIGH then 3 else 2), cap)))
	local ember = emitter(a, WHITE, c0, size * 0.55, speed * 1.3, life * 1.5, 1)
	ember.Texture = em
	ember.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, size * 0.55), NumberSequenceKeypoint.new(0.7, size * 0.35), NumberSequenceKeypoint.new(1, 0) })
	ember.Transparency = seq(0, 1)
	ember.Drag = 3.5
	ember.Acceleration = Vector3.new(0, -4, 0)
	ember:Emit(take(math.min(count * 1.5, cap)))
	local longest = life * 1.5
	if cap >= CAP_HIGH then
		local fl, sm = FX.flare, FX.smoke
		if fl then
			local f = emitter(a, WHITE:Lerp(c0, 0.3), c0, speed * 0.4, 0, 0.3, 1)
			f.Texture = fl
			f.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, speed * 0.15), NumberSequenceKeypoint.new(0.3, speed * 0.45), NumberSequenceKeypoint.new(1, 0) })
			f.Transparency = seq(0.3, 1)
			f.Lifetime = NumberRange.new(0.3)
			f.Speed = NumberRange.new(0)
			f.Rotation = NumberRange.new(0)
			f.RotSpeed = NumberRange.new(0)
			f:Emit(take(1))
		end
		if sm then
			local smoke = emitter(a, WHITE:Lerp(c0, 0.3), WHITE:Lerp(c1, 0.5), speed * 0.35, speed * 0.25, 1.4, 0.2)
			smoke.Texture = sm
			flip4(smoke)
			smoke.LightInfluence = 0.4
			smoke.Size = seq(speed * 0.25, speed * 0.5)
			smoke.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(0.5, 0.75), NumberSequenceKeypoint.new(1, 1) })
			smoke.RotSpeed = NumberRange.new(-20, 20)
			smoke:Emit(take(5))
			longest = math.max(longest, 1.4)
		end
	end
	Debris:AddItem(a, longest + 0.5)
	return true
end

-- one-shot sparkle burst at a point (cap: Day 7, a layered burst when its textures are uploaded)
local function burst(pos: Vector3, c0: Color3, c1: Color3, count: number, size: number, speed: number, life: number, cap: number?)
	local f = fit(pos, 0.8 * speed + 1.6 * size) -- the stars fly out 0.4 speed studs (drag 2.5); the fireball is smaller
	size, speed = size * f, speed * f
	if cap and richBurst(pos, c0, c1, count, size, speed, life, cap) then
		return
	end
	local a = anchor(CFrame.new(pos))
	local e = emitter(a, c0, c1, size, speed, life, 1)
	if STAR then
		e.Texture = STAR
		e.Size = seq(size * 1.6, 0)
	end
	e:Emit(math.min(count, 40))
	Debris:AddItem(a, life + 0.5)
end

-- radial light streaks flying out of a point (Legendary+ reveal moments)
local function streaks(pos: Vector3, color: Color3, k: number)
	if not STREAK then
		return
	end
	k *= fit(pos, 29 * k) -- out 13 k studs each way (speed 40 k, drag 3)
	local a = anchor(CFrame.new(pos))
	local e = emitter(a, WHITE, color, 1, 40 * k, 0.45, 1)
	e.Texture = STREAK
	e.Orientation = Enum.ParticleOrientation.VelocityParallel
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6 * k), NumberSequenceKeypoint.new(0.3, 2.2 * k), NumberSequenceKeypoint.new(1, 0) })
	e.Rotation = NumberRange.new(0, 0)
	e.RotSpeed = NumberRange.new(0, 0)
	e.Drag = 3
	e:Emit(24)
	Debris:AddItem(a, 1)
end

-- expanding flat shockwave ring of Neon segments (centre cf: the ring lies in the cf's XZ plane)
local function ring(cf: CFrame, color: Color3, r0: number, r1: number, dur: number, delay: number, thick: number)
	local f = fit(cf.Position, 2 * r1) -- (a delayed ring is sized now: the cover is gone by then)
	r0, r1, thick = r0 * f, r1 * f, thick * f
	if delay > 0 then
		later(delay, function()
			ring(cf, color, r0, r1, dur, 0, thick)
		end)
		return
	end
	local sh = FX.shock
	if sh then
		-- Day 7: one flat flipbook ring particle (VelocityPerpendicular, tiny speed along the cf's up axis lays it in the
		-- cf's XZ plane) instead of 18 neon blocks resized and moved every frame
		local a = anchor(cf)
		local e = emitter(a, WHITE:Lerp(color, 0.5), color, r1 * 2.1, 0.01, dur, 1)
		e.Texture = sh
		flip4(e)
		e.Size = seq(r1 * 2.0, r1 * 2.15) -- the texture's ring runs from 0.12 to 0.92 of the half width
		e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.5, 0.15), NumberSequenceKeypoint.new(1, 1) })
		e.Lifetime = NumberRange.new(dur)
		e.Speed = NumberRange.new(0.01)
		e.SpreadAngle = Vector2.zero
		e.Drag = 0
		e.RotSpeed = NumberRange.new(0)
		e.EmissionDirection = Enum.NormalId.Top
		e.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
		e:Emit(1)
		add(dur + 0.1, 0, { a }, function() end)
		return
	end
	local n = 18
	local segs: { Instance } = {}
	for _ = 1, n do
		table.insert(segs, glowPart(Enum.PartType.Block, Vector3.new(1, thick, thick * 1.6), color))
	end
	add(dur, delay, segs, function(u)
		local r = r0 + (r1 - r0) * easeOut(u)
		local len = 2 * math.pi * r / n * 1.08
		for i, s in segs do
			local p = s :: Part
			local a = (i / n) * math.pi * 2
			p.Size = Vector3.new(len, thick, thick * 1.6)
			p.CFrame = cf * CFrame.Angles(0, a, 0) * CFrame.new(0, 0, -r)
			p.Transparency = 0.1 + 0.9 * u
		end
	end)
end

-- vertical sky beam (core + glow) from a ground point
local function skyBeam(bottom: Vector3, height: number, color: Color3, width: number, dur: number)
	local a = anchor(CFrame.new(bottom))
	local a0 = Instance.new("Attachment")
	a0.Parent = a
	local a1 = Instance.new("Attachment")
	a1.Position = Vector3.new(0, height, 0)
	a1.Parent = a
	local beams: { Beam } = {}
	-- one coloured column: the white core over it bloomed into a glare that hid a Normal-size pet in front
	for k, spec in { { color, width, width * 1.4 } } do
		local b = Instance.new("Beam")
		b.Attachment0 = a0
		b.Attachment1 = a1
		b.Color = ColorSequence.new(spec[1] :: Color3)
		b.Width0 = spec[2] :: number
		b.Width1 = spec[3] :: number
		b.LightEmission = 1
		b.LightInfluence = 0
		b.FaceCamera = true
		b.Segments = 1
		b.Transparency = seq(1, 1)
		b.ZOffset = k
		if FX.beam then -- Day 7: soft edges and slow bands flowing up the column
			b.Texture = FX.beam :: string
			b.TextureMode = Enum.TextureMode.Wrap
			b.TextureLength = 24
			b.TextureSpeed = 0.35
		end
		b.Parent = a
		table.insert(beams, b)
	end
	add(dur, 0, { a }, function(u, t)
		local fade = math.min(1, t / 0.15, (1 - u) * dur / 0.5)
		local base = 1 - 0.45 * fade -- at 0.85 the column bloomed into a white wall behind the pet
		for _, b in beams do
			b.Transparency = seq(base, 1)
		end
	end)
end

-- spinning sun rays in the plane facing the camera (Beams from a centre attachment)
type Plane = CFrame | (() -> CFrame)
local function planeOf(p: Plane): CFrame
	return if typeof(p) == "CFrame" then p else (p :: () -> CFrame)()
end

-- r0 / alpha (Day 4, held rays): the rays start r0 studs out from the centre, so they ring the pet as a corona and no
-- bright hub piles up behind it (10 held rays through the centre washed a Legendary lion out to a white glow), and
-- `alpha` is their peak opacity (default 0.55)
local function rays(plane: Plane, color: Color3, n: number, len: number, width: number, dur: number, spin: number, r0: number?, alpha: number?)
	local planeCF = planeOf(plane)
	local a = anchor(planeCF)
	local c = Instance.new("Attachment")
	c.Parent = a
	local peak = alpha or 0.55
	local beams: { Beam } = {}
	for i = 1, n do
		local ang = (i / n) * math.pi * 2
		local tip = Instance.new("Attachment")
		tip.Position = Vector3.new(math.cos(ang) * len, math.sin(ang) * len, 0)
		tip.Parent = a
		local from = c
		if r0 then
			from = Instance.new("Attachment")
			from.Position = Vector3.new(math.cos(ang) * r0, math.sin(ang) * r0, 0)
			from.Parent = a
		end
		local b = Instance.new("Beam")
		b.Attachment0 = from
		b.Attachment1 = tip
		b.Color = ColorSequence.new(color) -- a white hub right behind the pet bloomed over it (Secret climax washed out)
		b.Width0 = width * (if r0 then 0.4 else 0.15)
		b.Width1 = width
		b.LightEmission = 1
		b.LightInfluence = 0
		b.FaceCamera = true
		b.Segments = 1
		b.Transparency = seq(1, 1)
		if FX.beam then -- Day 7: soft-edged rays with light flowing outward
			b.Texture = FX.beam :: string
			b.TextureMode = Enum.TextureMode.Stretch
			b.TextureLength = 1
			b.TextureSpeed = 0.5
		end
		b.Parent = a
		table.insert(beams, b)
	end
	add(dur, 0, { a }, function(u, t)
		a.CFrame = planeOf(plane) * CFrame.Angles(0, 0, t * spin)
		local fade = math.min(1, t / 0.12, (1 - u) * dur / 0.4)
		for _, b in beams do
			b.Transparency = seq(1 - peak * fade, 1)
		end
	end)
end

-- Day 4: a soft glow disc on the held backdrop plane (behind the pet, so the pet covers its middle). In the darker
-- sections a dark pet had nothing to stand out from (an Epic Galaxy Shark in Zodiac Nebula was purple on purple).
local function backGlow(plane: Plane, color: Color3, size: number, dur: number, peak: number)
	if not GLOW or peak <= 0.02 then
		return
	end
	local p = anchor(planeOf(plane))
	local bb = Instance.new("BillboardGui")
	bb.Size = UDim2.fromScale(size, size)
	bb.LightInfluence = 0
	bb.Parent = p
	local img = Instance.new("ImageLabel")
	img.BackgroundTransparency = 1
	img.Size = UDim2.fromScale(1, 1)
	img.Image = GLOW
	img.ImageColor3 = color
	img.ImageTransparency = 1
	img.Parent = bb
	add(dur, 0, { p }, function(u, t)
		p.CFrame = planeOf(plane)
		img.ImageTransparency = 1 - peak * math.min(1, t / 0.3, (1 - u) * dur / 0.5)
	end)
end

-- 0 in the bright day sections, 1 in the darkest (ZonesConfig Lighting.Brightness runs 2.8 down to 1.5)
local function sceneDark(): number
	return math.clamp((2.6 - game:GetService("Lighting").Brightness) / 1.1, 0, 1)
end

-- motes orbiting a centre (Mythic)
local function orbit(centre: Vector3, colors: { Color3 }, n: number, radius: number, size: number, dur: number)
	-- spark sprites (solid neon balls read as blobs in front of the pet under bloom); balls only without the sprite
	local motes: { Instance } = {}
	local imgs: { ImageLabel } = {}
	for i = 1, n do
		local c = colors[(i - 1) % #colors + 1]
		if SPARK then
			local p = anchor(CFrame.new(0, -500, 0))
			local bb = Instance.new("BillboardGui")
			bb.Size = UDim2.fromScale(size * 2.4, size * 2.4)
			bb.LightInfluence = 0
			bb.Parent = p
			local img = Instance.new("ImageLabel")
			img.BackgroundTransparency = 1
			img.Size = UDim2.fromScale(1, 1)
			img.Image = SPARK
			img.ImageColor3 = c
			img.Parent = bb
			imgs[i] = img
			table.insert(motes, p)
		else
			table.insert(motes, glowPart(Enum.PartType.Ball, Vector3.new(size, size, size), c))
		end
	end
	add(dur, 0, motes, function(u, t)
		local r = radius * (0.4 + 0.6 * easeOut(math.min(1, t / 0.6)))
		local fade = if u > 0.85 then (u - 0.85) / 0.15 else 0
		for i, m in motes do
			local p = m :: Part
			local a = t * 2.2 + (i / n) * math.pi * 2
			p.CFrame = CFrame.new(centre + Vector3.new(math.cos(a) * r, math.sin(t * 3 + i) * radius * 0.25, math.sin(a) * r))
			if imgs[i] then
				imgs[i].ImageTransparency = fade
			else
				p.Transparency = fade
			end
		end
	end)
end

-- rotating halo of glowing stars behind the pet (Secret): star sprites, neon diamonds only without the sprite
local function halo(plane: Plane, color: Color3, radius: number, size: number, dur: number, count: number?)
	local n = count or 14
	local stars: { Instance } = {}
	local imgs: { ImageLabel } = {}
	for i = 1, n do
		local c = if i % 2 == 0 then color else WHITE
		if STAR then
			local p = anchor(CFrame.new(0, -500, 0))
			local bb = Instance.new("BillboardGui")
			bb.Size = UDim2.fromScale(size * 3.2, size * 3.2)
			bb.LightInfluence = 0
			bb.Parent = p
			local img = Instance.new("ImageLabel")
			img.BackgroundTransparency = 1
			img.Size = UDim2.fromScale(1, 1)
			img.Image = STAR
			img.ImageColor3 = c
			img.ImageTransparency = 1
			img.Parent = bb
			table.insert(stars, p)
			imgs[i] = img
		else
			table.insert(stars, glowPart(Enum.PartType.Block, Vector3.new(size, size, size * 0.3), c))
		end
	end
	add(dur, 0, stars, function(u, t)
		local grow = easeOut(math.min(1, t / 0.8))
		local fade = if u > 0.88 then (u - 0.88) / 0.12 else 0.05
		for i, s in stars do
			local p = s :: Part
			local a = (i / n) * math.pi * 2 + t * 0.7
			p.CFrame = planeOf(plane) * CFrame.new(math.cos(a) * radius * grow, math.sin(a) * radius * grow, 0) * CFrame.Angles(0, 0, a + math.pi / 4)
			if imgs[i] then
				imgs[i].ImageTransparency = fade
			else
				p.Transparency = fade
			end
		end
	end)
end

-- rising sparkles from a ground disc (Legendary)
local function riser(bottom: Vector3, color: Color3, w: number, rate: number, dur: number)
	local a = anchor(CFrame.new(bottom), Vector3.new(w, 0.2, w))
	local e = emitter(a, color, WHITE, 0.5, 3, 1.8, 1)
	e.Acceleration = Vector3.new(0, 5, 0)
	e.SpreadAngle = Vector2.new(15, 15)
	e.EmissionDirection = Enum.NormalId.Top
	e.Rate = rate
	add(dur, 0, { a }, function(u)
		e.Enabled = u < 0.7
	end)
end

-- Bounding box centre, bottom and size factor (1 = a 4.5-stud pet) of a model; camera-facing plane behind it.
local function frame(model: Model, view: Vector3?): (Vector3, Vector3, number, CFrame)
	local cf, size = model:GetBoundingBox()
	local centre = cf.Position
	local bottom = centre - Vector3.new(0, size.Y / 2, 0)
	local k = math.max(0.6, math.max(size.X, size.Y, size.Z) / 4.5)
	local cam = workspace.CurrentCamera
	local toCam = if view then view elseif cam then cam.CFrame.Position - centre else -cf.LookVector
	toCam = Vector3.new(toCam.X, 0, toCam.Z)
	if toCam.Magnitude < 0.01 then
		toCam = Vector3.new(0, 0, -1)
	end
	local behind = centre - toCam.Unit * (size.Z * 0.5 + 0.6)
	return centre, bottom, k, CFrame.lookAt(behind, behind + toCam.Unit)
end

-- Plays the reveal effect for a pet model by tier name ("Pop" | "GoldBeam" | "DarkOrbit" | "Blackout").
-- view: the direction from the pet toward where the camera will be, when the camera has not cut there yet
-- hold / rank (Day 4): the aerial hero moment's length in seconds and the rarity rank 1..7 (see the header)
-- coverMax: the most of the frame's height its bursts, streaks and rings may fill (a near camera; nil = full size)
function PetVFX.Play(model: Model, tier: string, color: Color3, view: Vector3?, hold: number?, rank: number?, coverMax: number?)
	if not model.Parent then
		return
	end
	cover = coverMax
	local centre, bottom, k, plane0 = frame(model, view)
	local floor = CFrame.new(bottom + Vector3.new(0, 0.15, 0))
	local H = hold
	local R = math.clamp(rank or 1, 1, 7)
	budget = if R >= 5 then BUDGET_HIGH else BUDGET_LOW
	local cap = if R >= 5 then CAP_HIGH else CAP_LOW
	-- a held backdrop follows the pet (the catch lifts the rider 3 studs) and turns to the live camera
	local plane: Plane = plane0
	if H then
		local pivot0 = model:GetPivot().Position
		local depth = (plane0.Position - centre).Magnitude
		plane = function(): CFrame
			local c = if model.Parent then centre + (model:GetPivot().Position - pivot0) else centre
			local cam = workspace.CurrentCamera
			local toCam = if cam then cam.CFrame.Position - c else Vector3.zAxis
			toCam = Vector3.new(toCam.X, 0, toCam.Z)
			toCam = if toCam.Magnitude > 0.01 then toCam.Unit else Vector3.zAxis
			local behind = c - toCam * depth
			return CFrame.lookAt(behind, behind + toCam)
		end
	end
	-- sky columns stand well behind the pet (away from the camera), so their bloom never sits over its face
	-- (a fixed 2.5x of the half-depth put a Normal pet's column ~6 studs back: its bloom hid the Legendary lion)
	local back = bottom + (plane0.Position - centre).Unit * (k * 9 + 6)
	chunky(centre, R, if tier == "GoldBeam" then GOLD else color, k)
	if tier == "GoldBeam" or tier == "DarkOrbit" or tier == "Blackout" then
		streaks(centre, if tier == "GoldBeam" then GOLD elseif tier == "DarkOrbit" then MAGENTA else CYAN, k)
	end
	if tier == "GoldBeam" then
		burst(centre, GOLD, WHITE, 32, 0.9 * k, 14 * k, 1.0, cap)
		ring(floor, GOLD, 1 * k, 9 * k, 0.7, 0, 0.35 * k)
		ring(floor, WHITE, 1 * k, 6 * k, 0.6, 0.35, 0.25 * k)
		skyBeam(back, 80, GOLD, 5 * k, H or 3.0)
		if H then
			rays(plane, GOLD, 10, 10 * k, 2.0 * k, H, 0.35, 2.6 * k, 0.38)
		else
			rays(plane, GOLD, 8, 9 * k, 2.2 * k, 3.0, 0.6)
		end
		riser(bottom, GOLD, 4 * k, if H then 20 else 14, H or 3.0)
		if H then
			later(0.05, function()
				halo(plane, GOLD, 3.3 * k, 0.5 * k, H, 12)
			end)
		end
	elseif tier == "DarkOrbit" then
		burst(centre, VIOLET, MAGENTA, 30, 0.9 * k, 12 * k, 1.0, cap)
		skyBeam(back, 70, VIOLET, 3.5 * k, H or 5.0)
		orbit(centre, { VIOLET, MAGENTA, WHITE }, 8, 3.6 * k, 0.55 * k, H or 4.8)
		if H then
			rays(plane, VIOLET, 8, 10 * k, 2.0 * k, H, 0.3, 2.6 * k, 0.4)
			later(0.05, function()
				halo(plane, MAGENTA, 3.5 * k, 0.5 * k, H, 12)
			end)
		end
		ring(floor, CYAN, 1 * k, 8 * k, 0.8, 0, 0.3 * k)
		ring(floor, MAGENTA, 1 * k, 9 * k, 0.8, 0.3, 0.3 * k)
		ring(floor, VIOLET, 1 * k, 10 * k, 0.8, 0.6, 0.3 * k)
	elseif tier == "Blackout" then
		burst(centre, WHITE, GOLD, 40, 1.2 * k, 18 * k, 1.3, cap)
		burst(centre, VIOLET, CYAN, 24, 0.8 * k, 10 * k, 1.1)
		skyBeam(back, 90, Color3.fromRGB(220, 180, 255), 4 * k, if H then H + 1.5 else 7.0)
		later(0.03, function() -- two frames on: its 14 star billboards are the next biggest build
			halo(if H then plane else plane0 * CFrame.new(0, 0.6 * k, 0), GOLD, 3.4 * k, 0.55 * k, if H then H + 1.5 else 7.0)
		end)
		-- the rays end with the Secret hero beat; left on, they washed out the summary
		if H then
			rays(plane, Color3.fromRGB(220, 200, 255), 12, 12 * k, 2.2 * k, H + 0.6, 0.35, 2.8 * k, 0.4)
		else
			rays(plane, Color3.fromRGB(220, 200, 255), 10, 11 * k, 2.4 * k, 3.4, 0.35)
		end
		ring(floor, WHITE, 1 * k, 10 * k, 0.8, 0, 0.35 * k)
		ring(floor, GOLD, 1 * k, 11 * k, 0.8, 0.35, 0.3 * k)
		ring(floor, VIOLET, 1 * k, 12 * k, 0.8, 0.7, 0.3 * k)
	else -- Pop (Common..Epic)
		burst(centre, color, WHITE, 24, 0.7 * k, 10 * k, 0.8, cap)
		ring(floor, color, 0.8 * k, 5.5 * k, 0.5, 0, 0.25 * k)
		if H then -- the rays hold for the hero moment and grow with the rarity
			backGlow(plane, color:Lerp(WHITE, 0.7), (9 + R) * k, H, 0.7 * sceneDark())
			rays(plane, color, 5 + R, (6 + R * 0.9) * k, (1.5 + R * 0.1) * k, H, 0.5, 2.4 * k, 0.42)
			if R >= 4 then
				streaks(centre, color, k)
			end
			if R >= 3 then
				later(0.05, function()
					halo(plane, color, (2.5 + R * 0.2) * k, 0.42 * k, H, 6 + R * 2)
				end)
			end
			if R >= 4 then
				later(0.1, function()
					orbit(centre, { color, WHITE }, 6, 3.2 * k, 0.45 * k, H)
				end)
			end
		else
			rays(plane, color, 6, 5.5 * k, 1.6 * k, 0.8, 1.2)
		end
	end
	if H then
		-- every held tier: rising sparkles under the pet and a ring pulse every 0.9 s until the hold ends
		if tier ~= "GoldBeam" then
			riser(bottom, color, 3.6 * k, 5 + R * 3, H)
		end
		for i = 1, math.max(1, math.floor((H - 0.5) / 0.9)) do
			ring(floor, if i % 2 == 0 then WHITE else color, 0.8 * k, (5.5 + R * 0.7) * k, 0.6, i * 0.9, 0.2 * k)
		end
	end
	cover = nil
end

-- One-shot burst at a world point (pickups, landings, small reveals). noRing: stars only (the launch pad, where the
-- low launch camera saw the flat ring edge-on as a white bar). coverMax: as Play's
function PetVFX.Burst(position: Vector3, color: Color3, big: boolean, noRing: boolean?, coverMax: number?)
	if big then -- the Mythic catch burst (PlayRevealBurst): layered once the Day 7 textures are up; pickups stay light
		budget = BUDGET_HIGH
	end
	cover = coverMax
	burst(position, color, WHITE, if big then 36 else 20, if big then 1.0 else 0.6, if big then 16 else 9, 0.9, if big then CAP_HIGH else nil)
	if not noRing then
		ring(CFrame.new(position), color, 0.5, if big then 9 else 5, 0.5, 0, if big then 0.35 else 0.22)
	end
	cover = nil
end

-- Day 11: how loud each modifier is. rate = sparks a second, star = big slow twinkles a second, light = glow on the
-- ground and the pets beside it (no shadows; only on the rare ones, so a full pen stays cheap).
-- Day 13: size = spark and twinkle size. The variant ladder (Golden .. Cosmic) grows on every step; about 1 pet in 3
-- now wears one, so lights stay on the two rarest.
local AURA: { [string]: { rate: number, star: number, light: number, size: number } } = {
	Golden = { rate = 8, star = 1.2, light = 0, size = 1 },
	Emerald = { rate = 9, star = 1.4, light = 0, size = 1.05 },
	Ruby = { rate = 10, star = 1.6, light = 0, size = 1.1 },
	Diamond = { rate = 12, star = 2, light = 0, size = 1.15 },
	Solar = { rate = 12, star = 1.5, light = 1.2, size = 1 },
	Storm = { rate = 14, star = 2, light = 1.4, size = 1 },
	Rainbow = { rate = 14, star = 2.2, light = 1.2, size = 1.2 },
	Eclipse = { rate = 16, star = 2, light = 1.2, size = 1 },
	Cosmic = { rate = 18, star = 3, light = 1.6, size = 1.3 },
	Flurry = { rate = 4, star = 0.8, light = 0, size = 0.9 },
	Blizzard = { rate = 14, star = 1.4, light = 0, size = 1 },
	Borealis = { rate = 3, star = 1.8, light = 1.2, size = 1 },
}

-- comes in, holds at `peak`, goes out
local function fade(peak: number): NumberSequence
	return NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, peak), NumberSequenceKeypoint.new(0.65, peak), NumberSequenceKeypoint.new(1, 1) })
end

-- Mutation aura: sparks and twinkles from the given part's volume. Returns the spark emitter.
function PetVFX.Aura(part: BasePart, mut: string, color: Color3, scale: number): ParticleEmitter
	local dark = mut == "Eclipse"
	local a = AURA[mut] or AURA.Golden
	local e = emitter(part, color, if dark then Color3.fromRGB(40, 20, 70) else WHITE, 0.35 * scale * a.size, 0.8, 1.6, if dark then 0.15 else 1)
	if mut == "Rainbow" then
		e.Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 80, 80)),
			ColorSequenceKeypoint.new(0.33, Color3.fromRGB(255, 230, 60)),
			ColorSequenceKeypoint.new(0.66, Color3.fromRGB(60, 220, 255)),
			ColorSequenceKeypoint.new(1, Color3.fromRGB(200, 90, 255)),
		})
	elseif mut == "Cosmic" then -- white star sparks over the dark navy body
		e.Color = ColorSequence.new(WHITE, Color3.fromRGB(120, 220, 255))
	elseif mut == "Diamond" then -- white glints with a pale fire
		e.Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, WHITE),
			ColorSequenceKeypoint.new(0.5, Color3.fromRGB(200, 245, 255)),
			ColorSequenceKeypoint.new(1, Color3.fromRGB(255, 215, 245)),
		})
	end
	e.Rate = a.rate
	e.Drag = 0
	e.Transparency = seq(0.1, 1)
	e.Acceleration = if mut == "Solar" then Vector3.new(0, 1.5, 0) else Vector3.zero
	if mut == "Flurry" or mut == "Blizzard" then
		local storm = mut == "Blizzard"
		e.Texture = FX.snow or e.Texture
		e.Color = ColorSequence.new(WHITE, if storm then Color3.fromRGB(150, 210, 255) else color)
		e.LightEmission = 0.4
		e.Size = NumberSequence.new((if storm then 0.45 else 0.8) * scale)
		e.Transparency = fade(0.05)
		e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
		e.ZOffset = 0.5
		if storm then -- they leave it to all sides, and one wind takes them all
			e.EmissionDirection, e.SpreadAngle = Enum.NormalId.Front, Vector2.new(12, 180)
			e.Lifetime, e.Speed = NumberRange.new(0.7, 1.1), NumberRange.new(3 * scale, 5 * scale)
			e.Acceleration = Vector3.new(9, -1, 4) * scale
		else -- a few big ones sink slowly
			e.Lifetime, e.Speed, e.RotSpeed = NumberRange.new(2, 2.8), NumberRange.new(0.2, 0.5), NumberRange.new(-35, 35)
			e.Acceleration = Vector3.new(0, -0.6 * scale, 0)
		end
	elseif mut == "Borealis" then -- thin curtains of northern light rise from it, green over cyan into violet
		e.Texture = FX.curtain or e.Texture
		e.Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, color),
			ColorSequenceKeypoint.new(0.45, Color3.fromRGB(80, 225, 255)),
			ColorSequenceKeypoint.new(1, Color3.fromRGB(175, 110, 255)),
		})
		e.Size = seq(1.2 * scale, 2.2 * scale)
		e.Transparency = fade(0.3)
		e.Orientation = Enum.ParticleOrientation.FacingCameraWorldUp
		e.Rotation, e.RotSpeed = NumberRange.new(90), NumberRange.new(0)
		e.EmissionDirection, e.SpreadAngle = Enum.NormalId.Top, Vector2.new(15, 15)
		e.Lifetime, e.Speed = NumberRange.new(1.6, 2.2), NumberRange.new(0.6 * scale, 1.1 * scale)
	end
	e.Name = "MutationAura"
	local star = emitter(part, WHITE, color, 0.9 * scale, 0.7, 1.1, 1)
	star.Name = "MutationStar"
	star.Color = ColorSequence.new(WHITE, if dark or mut == "Cosmic" then Color3.fromRGB(150, 220, 255) else color)
	star.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.4, 0.9 * scale * a.size), NumberSequenceKeypoint.new(1, 0) })
	star.Transparency = seq(0, 0.3)
	star.Speed = NumberRange.new(0)
	star.Rate = a.star
	star.Drag = 0
	star.ZOffset = 0.6
	if a.light > 0 then
		local l = Instance.new("PointLight")
		l.Name = "MutationLight"
		l.Color = if mut == "Cosmic" then Color3.fromRGB(120, 130, 255) else color
		l.Brightness = a.light
		l.Range = math.min(7 + 3 * scale, 16)
		l.Shadows = false
		l.Parent = part
	end
	return e
end

-- Advance every running effect; call once per frame.
function PetVFX.Step(dt: number)
	for i = #pending, 1, -1 do
		local q = pending[i]
		q.t += dt
		if q.t >= 0 then
			table.remove(pending, i)
			q.build()
		end
	end
	for i = #active, 1, -1 do
		local e = active[i]
		e.t += dt
		if e.t >= e.dur then
			for _, p in e.parts do
				p:Destroy()
			end
			table.remove(active, i)
		elseif e.t >= 0 then
			e.step(e.t / e.dur, e.t)
		end
	end
end

function PetVFX.Count(): number
	return #active
end

function PetVFX.Clear()
	table.clear(pending)
	for _, e in active do
		for _, p in e.parts do
			p:Destroy()
		end
	end
	table.clear(active)
end

return PetVFX
