--!strict
-- WindJars (2026-12-19, the after-fall remake: storyboards qa/canvas/10-motion-storyboards/v2-01 to v2-09; replaces
-- RescueCages): Aeolus's three clay wind jars, one per rescue slot. They tumble out of his cloud with the player, thud
-- down round the crash, and are the pick: each jar's cracks leak its pet's real rarity colour (the server sends the
-- tier, nothing more), faint at rest and bright under the hover. The pick's timer is the pressure in the jars: they
-- rattle harder, wind hisses out of the corks and the cracks spread (15 s the hiss, 25 s the jars hop). A tap picks a
-- jar, a second tap within DOUBLE seconds uncorks it at once. Then the corks: the picked one pops under the player's
-- tugs and its wind spouts the pet out; the others blow by themselves and whisk their pets away.
-- Set space as WakeSets: origin = the pile the player lands in, -Z away from the camera, +X camera right (the jars' side).
--   New(set, slots, places, calm, sfx) -> J     places[i] = jar i's spot on the ground (set space)
--   J.Place[i], J.Tall[i], J.Mid[i]              where each stands and how tall it is (studs)
--   J.Air(i, cf?)       holds jar i at a world CFrame (the fall); nil puts it back on its place
--   J.Bounce(i)         the landing's thud and one small bounce, on its place
--   J.Awake(on)         input on or off (the pick);  J.OnHover(i?), J.OnTap(i), J.OnDouble(i);  J.ForceHover(i?) (QA)
--   J.Pressure(p)       0..1 over the pick's fuse;  J.SetPicked(i, on);  J.Hop(i)
--   J.Strain(i, k)      how hard jar i shakes (the tugs); J.Show(i, color?, bright?) the glow's colour and brightness
--   J.Lift(i, studs)    the fake-out's rise;  J.Pop(i, power) the cork flies (1 a pop, 3 a rocket) and the wind spouts
--   J.Spout(i, on, height?) the whirlwind out of the mouth;  J.MouthAt(i), J.CorkAt(i) world points
--   J.Step(dt), J.Clear(eye, points, dt), J.Destroy()
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig") :: ModuleScript) :: any
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any
local CutsceneArt = require((script.Parent :: Instance):WaitForChild("CutsceneArt", 10) :: ModuleScript) :: any

local M = {}

local RGB = Color3.fromRGB
local WHITE = Color3.new(1, 1, 1)
local UNLIT = RGB(58, 33, 22) -- the art's unlit crack colour (WindJar.json unlit_crack)
local GOLD = RGB(255, 205, 90)
local DOUBLE = 0.38 -- seconds between two taps on one jar that uncork it at once (Day 22's double click)
local sin, clamp = math.sin, math.clamp

local function smooth(x: number): number
	x = clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

-- the rarity a tier stands for (its colour)
local byTier: { [number]: any } = {}
for _, r in PetsConfig.Rarities do
	byTier[r.Tier] = r
end
function M.Color(tier: number): Color3
	local r = byTier[math.floor(tier)] or byTier[1]
	return if r then r.Color else WHITE
end

local function quiet(p: BasePart)
	p.Anchored, p.CanCollide, p.CanTouch, p.CastShadow = true, false, false, false
end

local function emitter(parent: Instance, image: string?, o: any): ParticleEmitter?
	if not image then
		return nil
	end
	local e = Instance.new("ParticleEmitter")
	e.Texture = image
	e.LightEmission, e.LightInfluence = o.Light or 0.6, 0
	e.Color = ColorSequence.new(o.Color or WHITE)
	e.Size = o.Size
	e.Transparency = o.Alpha
	e.Lifetime, e.Speed = o.Life, o.Speed
	e.Rotation, e.RotSpeed = o.Rot or NumberRange.new(0, 360), o.RotSpeed or NumberRange.new(-90, 90)
	e.SpreadAngle = o.Spread or Vector2.new(12, 12)
	e.Acceleration = o.Accel or Vector3.zero
	e.EmissionDirection = Enum.NormalId.Top
	e.Rate = 0
	e.Parent = parent
	return e
end

function M.New(set: CFrame, slots: { any }, places: { Vector3 }, calm: boolean, sfx: (string, any?) -> ()): any
	local J: any = { Place = {}, Tall = {}, Mid = {} }
	local folder = Instance.new("Folder")
	folder.Name = "WindJars"
	local jars: { any } = {}
	local clock = 0
	local awake = false
	local hovered: number? = nil
	local forced: number? = nil
	local pressure = 0
	local hissOn = false

	for i, slot in slots do
		local tier = math.max(1, math.floor(tonumber(slot.Tier) or 1))
		local art = CutsceneArt.Jar()
		local model = art.model :: Model
		model.Name = "Jar" .. i
		local place = places[i] or Vector3.new(6 + 2 * i, 0, -4 + 4 * i)
		-- the cork's parts ride the jar until the pop: their place in the jar's own frame
		local pivot = model:GetPivot()
		local cork: { { p: BasePart, off: CFrame } } = {}
		for _, p in art.corkParts do
			table.insert(cork, { p = p, off = pivot:ToObjectSpace(p.CFrame) })
		end
		-- a crack's glow stage: the art's Crack1..3 in order (the stand-in's fourth counts as the third)
		local cracks: { { p: BasePart, stage: number } } = {}
		for _, g in art.glows do
			local n = tonumber(string.match(g.Name, "(%d+)$")) or 1
			table.insert(cracks, { p = g, stage = math.clamp(n, 1, 3) })
		end
		-- two little eyes in the first crack (the stand-in brings its own)
		local eyes: { BasePart } = table.clone(art.eyes)
		if #eyes == 0 then
			local c1: BasePart? = nil
			for _, c in cracks do
				if c.stage == 1 then
					c1 = c.p
				end
			end
			if c1 then
				local o = pivot:PointToObjectSpace(c1.Position)
				local out = Vector3.new(o.X, 0, o.Z)
				out = if out.Magnitude > 0.05 then out.Unit else -Vector3.zAxis
				local side = Vector3.new(-out.Z, 0, out.X)
				for _, s in { -1, 1 } do
					local e = Instance.new("Part")
					e.Name = "Eye"
					e.Size = Vector3.new(0.09, 0.13, 0.06)
					e.Material, e.Color = Enum.Material.Neon, WHITE
					quiet(e)
					e.CanQuery = false
					e.CFrame = pivot * CFrame.lookAt(o + out * 0.08 + side * (0.08 * s) + Vector3.new(0, 0.02, 0), o + out * 2 + side * (0.08 * s))
					e.Parent = model
					table.insert(eyes, e)
				end
			end
		end
		local eyeOff: { CFrame } = {}
		for k, e in eyes do
			eyeOff[k] = pivot:ToObjectSpace(e.CFrame)
		end
		-- the hit box for taps and the hover (the art's parts take no queries)
		local hit = Instance.new("Part")
		hit.Name = "Hit"
		hit.Transparency = 1
		hit.Size = Vector3.new(art.wide + 1, art.tall + 1, art.wide + 1)
		quiet(hit)
		hit.CanQuery = true
		hit:SetAttribute("Slot", i)
		hit.Parent = model
		-- the glow's light, the wisps out of the cork, the rays of a rare jar, the spout
		local core = Instance.new("Part")
		core.Name = "Core"
		core.Transparency, core.Size = 1, Vector3.new(0.2, 0.2, 0.2)
		quiet(core)
		core.CanQuery = false
		core.Parent = model
		local light = Instance.new("PointLight")
		light.Brightness, light.Range, light.Shadows = 0, 7, false
		light.Parent = core
		local mouth = Instance.new("Part")
		mouth.Name = "Mouth"
		mouth.Transparency, mouth.Size = 1, Vector3.new(0.6, 0.2, 0.6)
		quiet(mouth)
		mouth.CanQuery = false
		mouth.Parent = model
		local color = M.Color(tier)
		local wisp = emitter(mouth, UITheme.asset("vfx_wisp"), { Color = WHITE:Lerp(color, 0.35), Light = 0.4,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(1, 1.1) }),
			Alpha = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0.55), NumberSequenceKeypoint.new(1, 1) }),
			Life = NumberRange.new(0.5, 0.9), Speed = NumberRange.new(3, 6) })
		local rays = emitter(core, UITheme.asset("vfx_godray") or UITheme.asset("vfx_beam_soft"), { Color = color, Light = 1,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(1, 2.4) }),
			Alpha = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, 0.45), NumberSequenceKeypoint.new(1, 1) }),
			Life = NumberRange.new(0.5, 0.8), Speed = NumberRange.new(1, 2), Spread = Vector2.new(180, 180), RotSpeed = NumberRange.new(-20, 20) })
		local spout = emitter(mouth, UITheme.asset("vfx_vortex") or UITheme.asset("vfx_wisp"), { Color = WHITE:Lerp(color, 0.5), Light = 0.7,
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.8), NumberSequenceKeypoint.new(0.6, 2.2), NumberSequenceKeypoint.new(1, 3.2) }),
			Alpha = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.9), NumberSequenceKeypoint.new(0.15, 0.25), NumberSequenceKeypoint.new(1, 1) }),
			Life = NumberRange.new(0.7, 1.0), Speed = NumberRange.new(9, 13), Spread = Vector2.new(6, 6), RotSpeed = NumberRange.new(-400, -250),
			Accel = Vector3.new(0, 4, 0) })
		local streak = emitter(mouth, UITheme.asset("vfx_speedline") or UITheme.asset("vfx_streak"), { Color = WHITE:Lerp(color, 0.25), Light = 0.9,
			Size = NumberSequence.new(0.35), Alpha = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0.2), NumberSequenceKeypoint.new(1, 1) }),
			Life = NumberRange.new(0.35, 0.55), Speed = NumberRange.new(16, 24), Spread = Vector2.new(10, 10), Rot = NumberRange.new(0), RotSpeed = NumberRange.new(0) })
		if streak then
			streak.Orientation = Enum.ParticleOrientation.VelocityParallel
		end
		-- the hover ring on the ground under the jar
		local ring = Instance.new("Part")
		ring.Name = "Ring"
		ring.Transparency = 1
		ring.Size = Vector3.new(art.wide * 1.7, 0.05, art.wide * 1.7)
		quiet(ring)
		ring.CanQuery = false
		local decal: Decal? = nil
		local ringId = UITheme.asset("vfx_ring_hd") or UITheme.asset("vfx_ring")
		if ringId then
			local d = Instance.new("Decal")
			d.Face = Enum.NormalId.Top
			d.Texture = ringId
			d.Transparency = 1
			d.Parent = ring
			decal = d
		end
		ring.Parent = folder
		model.Parent = folder
		J.Place[i], J.Tall[i], J.Mid[i] = place, art.tall, art.tall * 0.5
		jars[i] = {
			art = art, model = model, tier = tier, color = color, shown = color, bright = -1, place = place, air = nil :: CFrame?,
			cork = cork, cracks = cracks, eyes = eyes, eyeOff = eyeOff, hit = hit, core = core, light = light, mouth = mouth,
			wisp = wisp, rays = rays, spout = spout, streak = streak, ring = ring, decal = decal,
			bounceAt = -10, hopAt = -10, tapAt = -10, strain = 0, lift = 0, liftNow = 0, picked = false,
			popAt = -1, popPower = 1, corkFrom = CFrame.new(), spoutOn = false, spoutH = 6, phase = (i - 1) * 2.1,
			blinkAt = 1 + i * 0.7, rattleAt = 0.4 * i, hoverK = 0, shownAt = -1,
		}
	end
	folder.Parent = workspace

	local function slotAt(ray: Ray): number?
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Include
		params.FilterDescendantsInstances = { folder }
		local r = workspace:Raycast(ray.Origin, ray.Direction * 500, params)
		local inst: Instance? = if r then r.Instance else nil
		while inst and inst ~= folder do
			local s = inst:GetAttribute("Slot")
			if type(s) == "number" then
				return s
			end
			inst = inst.Parent
		end
		return nil
	end

	function J.Air(i: number, cf: CFrame?)
		local j = jars[i]
		if j then
			j.air = cf
		end
	end

	function J.Bounce(i: number)
		local j = jars[i]
		if j then
			j.air = nil
			j.bounceAt = clock
		end
	end

	function J.Awake(on: boolean)
		awake = on
		if not on then
			forced = nil
		end
	end

	function J.ForceHover(i: number?)
		forced = i
	end

	function J.Pressure(p: number)
		pressure = clamp(p, 0, 1)
	end

	function J.SetPicked(i: number, on: boolean)
		local j = jars[i]
		if j then
			j.picked = on
			if on then
				j.hopAt = clock
			end
		end
	end

	function J.Hop(i: number)
		local j = jars[i]
		if j then
			j.hopAt = clock
		end
	end

	function J.Strain(i: number, k: number)
		local j = jars[i]
		if j then
			j.strain = k
		end
	end

	-- the glow's colour (a fake-out flickers it to the next tier's and back) and its brightness 0..1 (-1: the pick's own)
	function J.Show(i: number, color: Color3?, bright: number?)
		local j = jars[i]
		if j then
			j.shown = color or j.color
			j.bright = bright or -1
		end
	end

	function J.Lift(i: number, studs: number)
		local j = jars[i]
		if j then
			j.lift = studs
		end
	end

	local function frameOf(j: any): CFrame
		return j.model:GetPivot()
	end

	function J.MouthAt(i: number): Vector3
		local j = jars[i]
		return if j then j.mouth.Position else set.Position
	end

	function J.CorkAt(i: number): Vector3
		local j = jars[i]
		if not j then
			return set.Position
		end
		return (frameOf(j) * CFrame.new(0, j.art.tall, 0)).Position
	end

	-- the cork leaves: power 1 pops it a few studs up, 3 rockets it out of the picture; the wind spouts after it
	function J.Pop(i: number, power: number)
		local j = jars[i]
		if not j or j.popAt >= 0 then
			return
		end
		j.popAt, j.popPower = clock, power
		j.corkFrom = frameOf(j)
		j.strain = 0
		local burst = j.streak :: ParticleEmitter?
		if burst and not calm then
			burst:Emit(math.floor(10 * power))
		end
		J.Spout(i, true)
	end

	function J.Spout(i: number, on: boolean, height: number?)
		local j = jars[i]
		if j then
			j.spoutOn = on
			j.spoutH = height or j.spoutH
		end
	end

	-- a jar's whole picture: its pivot this frame (place or air, bounce, hop, rattle, strain, lift)
	local function pose(j: any, i: number): CFrame
		if j.air then
			return j.air
		end
		local y = 0
		local b = clock - j.bounceAt
		if b >= 0 and b < 0.32 then -- one small bounce after the thud
			y += 0.55 * sin(math.pi * b / 0.32)
		end
		local h = clock - j.hopAt
		if h >= 0 and h < 0.3 then
			y += 0.7 * sin(math.pi * h / 0.3)
		end
		-- the last seconds of the fuse: the jars hop by themselves
		if pressure > 0.83 and not calm and j.popAt < 0 then
			y += 0.35 * math.max(0, sin(clock * 9 + j.phase))
		end
		y += j.liftNow
		local shake = (0.03 + 0.12 * pressure + 0.06 * j.hoverK) * (if j.popAt >= 0 then 0 else 1) + 0.16 * j.strain
		if calm then
			shake = 0
		end
		local rx = shake * sin(clock * 31 + j.phase)
		local rz = shake * sin(clock * 37 + 1.7 * j.phase)
		local face = set:VectorToWorldSpace(Vector3.new(-1, 0, 0.35)) -- the jars' fronts (the cracks) turn toward the pile
		local at = set * (j.place + Vector3.new(0, y, 0))
		return CFrame.lookAt(at, at + Vector3.new(face.X, 0, face.Z)) * CFrame.Angles(rx, 0, rz)
	end

	local function setHover(now: number?)
		if now == hovered then
			return
		end
		hovered = now
		if now and jars[now] then
			sfx("UIClick", { Volume = 0.25, Pitch = 1.3 })
			sfx("JarRattle", { Volume = 0.45, Pitch = 1 + 0.05 * now, At = jars[now].hit })
		end
		if J.OnHover then
			J.OnHover(now)
		end
	end

	local conn = UserInputService.InputBegan:Connect(function(input: InputObject, processed: boolean)
		if processed or not awake then
			return
		end
		local kind = input.UserInputType
		if kind ~= Enum.UserInputType.MouseButton1 and kind ~= Enum.UserInputType.Touch then
			return
		end
		local cam = workspace.CurrentCamera
		if not cam then
			return
		end
		local i = slotAt(cam:ScreenPointToRay(input.Position.X, input.Position.Y))
		local j = if i then jars[i] else nil
		if not (i and j) or j.popAt >= 0 then
			return
		end
		-- a second tap on the same jar within DOUBLE seconds uncorks it at once (OnDouble); the first one picked it
		if os.clock() - j.tapAt < DOUBLE and J.OnDouble then
			j.tapAt = -10
			J.OnDouble(i)
			return
		end
		j.tapAt = os.clock()
		if kind == Enum.UserInputType.Touch then -- touch has no hover: the tap leans in too
			setHover(i)
		end
		if J.OnTap then
			J.OnTap(i)
		end
	end)

	function J.Step(dt: number)
		clock += dt
		local cam = workspace.CurrentCamera
		-- the hover: the mouse's ray each frame (a touch hovers what it tapped), or the QA seam's
		if awake then
			local now: number? = forced
			if not now and cam and UserInputService.MouseEnabled and Players.LocalPlayer:GetAttribute("UIModalOpen") ~= true then
				local m = UserInputService:GetMouseLocation()
				now = slotAt(cam:ViewportPointToRay(m.X, m.Y))
			elseif not now and UserInputService.TouchEnabled and not UserInputService.MouseEnabled then
				now = hovered
			end
			setHover(now)
		elseif hovered then
			setHover(nil)
		end
		-- the pressure's hiss: from half the fuse on, louder to the end
		local hiss = if awake then smooth((pressure - 0.5) / 0.5) else 0
		if hiss > 0.01 then
			hissOn = true
			sfx("WindHiss", { Volume = 0.12 + 0.4 * hiss, Pitch = 0.9 + 0.3 * hiss })
		elseif hissOn then
			hissOn = false
			sfx("WindHiss", { Stop = true })
		end
		for i, j in jars do
			if not j.model.Parent then
				continue
			end
			j.hoverK += ((if hovered == i or j.picked then 1 else 0) - j.hoverK) * math.min(1, dt * 8)
			j.liftNow += (j.lift - j.liftNow) * math.min(1, dt * 7)
			local cf = pose(j, i)
			j.model:PivotTo(cf)
			-- the cork: on the jar until the pop, then up and away, turning
			if j.popAt >= 0 then
				local u = clock - j.popAt
				local v = 14 + 10 * j.popPower
				local top = j.corkFrom * CFrame.new(0, v * u - 0.5 * 40 * u * u, 0) * CFrame.Angles(u * 9, 0, u * 6)
				for _, c in j.cork do
					c.p.CFrame = top * c.off
					c.p.LocalTransparencyModifier = smooth((u - 0.6) / 0.5)
				end
			end
			-- eyes: open, a quick blink now and then (hidden once the jar is open)
			local blink = clock >= j.blinkAt and clock < j.blinkAt + 0.12
			if clock >= j.blinkAt + 0.12 then
				j.blinkAt = clock + 1.8 + 1.7 * ((i * 0.37 + clock * 0.13) % 1)
			end
			for k, e in j.eyes do
				e.CFrame = cf * j.eyeOff[k]
				e.LocalTransparencyModifier = if blink or j.popAt >= 0 then 1 else 0
			end
			-- the glow: honest colour, faint at rest; the cracks light stage by stage as the pressure (or the strain) rises
			local crack = 0.35 + 0.5 * pressure + 0.25 * j.hoverK + 0.4 * j.strain
			local level = if j.bright >= 0 then j.bright else (0.42 + 0.58 * j.hoverK)
			if j.popAt >= 0 then
				level *= 1 - smooth((clock - j.popAt) / 0.8)
			end
			local col = j.shown
			for _, c in j.cracks do
				local s = if c.stage == 1 then clamp(crack * 1.6, 0, 1) elseif c.stage == 2 then clamp((crack - 0.35) / 0.4, 0, 1) else clamp((crack - 0.6) / 0.4, 0, 1)
				local a = s * level
				if not calm and a > 0 then
					a *= 0.85 + 0.15 * sin(clock * 6 + j.phase + c.stage)
				end
				c.p.Color = UNLIT:Lerp(col, clamp(a, 0, 1))
				c.p.Material = if a > 0.06 then Enum.Material.Neon else Enum.Material.SmoothPlastic
			end
			j.core.CFrame = cf * CFrame.new(0, j.art.tall * 0.45, 0)
			j.light.Color = col
			j.light.Brightness = (0.35 + 2.2 * level * clamp(crack, 0, 1)) * (if j.popAt >= 0 then 0.4 else 1)
			j.light.Range = 6 + 5 * j.hoverK + 4 * j.strain
			j.mouth.CFrame = cf * CFrame.new(0, j.art.tall + 0.1, 0)
			local wisp = j.wisp :: ParticleEmitter?
			if wisp then
				wisp.Rate = if calm or j.popAt >= 0 or j.air then 0 else 1 + 9 * pressure + 6 * j.strain + 2 * j.hoverK
			end
			local rays = j.rays :: ParticleEmitter?
			if rays then
				rays.Color = ColorSequence.new(col)
				rays.Rate = if calm or j.popAt >= 0 then 0 else (if j.tier >= 5 then 6 * j.hoverK + 10 * j.strain else 4 * j.strain)
			end
			local spout = j.spout :: ParticleEmitter?
			if spout then
				spout.Rate = if j.spoutOn then (if calm then 8 else 34) else 0
				spout.Speed = NumberRange.new(j.spoutH * 1.4, j.spoutH * 2)
				spout.Color = ColorSequence.new(WHITE:Lerp(col, 0.5))
			end
			-- the ring under a hovered or picked jar: white and pulsing, gold and tight once picked
			local ring = j.ring :: BasePart
			local onGround = j.air == nil
			ring.CFrame = set * CFrame.new(j.place + Vector3.new(0, 0.06, 0))
			local d = j.decal :: Decal?
			if d then
				local show = if onGround and j.popAt < 0 then math.max(j.hoverK, if j.picked then 1 else 0) else 0
				d.Color3 = if j.picked then GOLD else WHITE
				d.Transparency = 1 - show * (if j.picked then 0.95 else 0.55 + 0.25 * sin(clock * 6))
				local s = j.art.wide * (if j.picked then 1.35 else 1.7)
				ring.Size = Vector3.new(s, 0.05, s)
			end
			-- a soft rattle now and then while they wait; faster under the pressure
			if awake and not calm and j.popAt < 0 and clock >= j.rattleAt then
				j.rattleAt = clock + 2.6 - 2 * pressure + 0.5 * ((i * 0.61 + clock) % 1)
				sfx("JarRattle", { Volume = 0.18 + 0.3 * pressure, Pitch = 0.95 + 0.06 * i, At = j.hit })
			end
		end
	end

	-- a jar between the camera and whoever it looks at fades out of the way (WakeSets.Clear does the props)
	function J.Clear(eye: Vector3, points: { Vector3 }, dt: number)
		for _, j in jars do
			if not j.model.Parent or j.air then
				continue
			end
			local centre = (j.model:GetPivot() * CFrame.new(0, j.art.tall * 0.5, 0)).Position
			local r = 0.5 * math.max(j.art.tall, j.art.wide)
			local hit = (eye - centre).Magnitude < r + 1.5
			for _, q in points do
				if hit then
					break
				end
				if (q - centre).Magnitude > r + 0.5 then
					local d = q - eye
					local u = math.clamp((centre - eye):Dot(d) / math.max(d:Dot(d), 1e-6), 0, 0.92)
					hit = (eye + d * u - centre).Magnitude < r
				end
			end
			local a = clamp((j.clear or 0) + (if hit then dt else -dt) * 6, 0, 0.8)
			if a ~= j.clear then
				j.clear = a
				for _, d in j.model:GetDescendants() do
					if d:IsA("BasePart") and d.Name ~= "Hit" and d.Name ~= "Eye" and d.Name ~= "Cork" then
						d.LocalTransparencyModifier = a
					end
				end
			end
		end
	end

	function J.Destroy()
		conn:Disconnect()
		if hissOn then
			sfx("WindHiss", { Stop = true })
		end
		folder:Destroy()
	end

	return J
end

return M
