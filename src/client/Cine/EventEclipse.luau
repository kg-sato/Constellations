--!nocheck
-- Cine/EventEclipse (2026-12-23, docs/FILM_VARIETY.md section 4): the Eclipse comes over the hub, "the shadow", about 9 s, in five long
-- pictures. Nobody flies and nothing explodes. Very wide, the sun over the valley: the black moon comes in from the side, and out of the
-- depth of the valley the edge of its shadow runs at us over the sections' walls, the gate and the lawn, and lamp after lamp lights up
-- behind it, on the balloons, the windmills and the hub's rim; on the lawn he plays with his own long shadow, claws first, then wings,
-- and does not see what comes up behind him until it has swallowed his shadow piece by piece; he looks for it under his shoe, then at
-- us; over the gate: the last bead of light, the dark, the ring lights up and the petals begin to rise; before the night sky: its light
-- turns him round and lifts him and every petal round him, his arms round himself; they all come softly down before the player's own
-- camera.
-- The shadow on the land is a volume, long dark blocks lying in the climb of the valley: so its edge bends over all that stands in its way.
-- Cine/EventFilm asks for the film and hands over what it has measured (c); the sky is Flight/EventArrival's, on this film's clock.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local BodyPose = require(Flight:WaitForChild("BodyPose"))

local EventEclipse = {}

local V, CF, ANG, RGB, rad = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB, math.rad
local U = Vector3.yAxis
-- seconds of the film: on the lawn, he makes wings of his arms, the edge runs, it has it all, he looks under his shoe, he looks at us, over the gate
local PLAY, BIRD, RUN, ALL, SHOE, US, SKY = 2, 2.55, 2.75, 3.2, 3.16, 3.46, 3.7
-- seconds after the hit: the cut to him, the front, the player's camera, his toes, the end
local HIM, FRONT, HOME, TOES, LAST = 1.15, 1.3, 3, 3.72, 4.55
local CLIMB = CFrame.Angles(rad(20), 0, 0) -- CorridorMath.SLOPE_RAD
local OUT = CLIMB.ZVector -- out of the valley, down to us
local HIGH = 6 -- how far he rises
local DARK = { Brightness = 0.9, OutdoorAmbient = RGB(96, 90, 142), Ambient = RGB(72, 66, 114) }
local NEW = { Brightness = 1.7, OutdoorAmbient = RGB(188, 142, 214), Ambient = RGB(144, 106, 174) }
local ROSE, PALE, LAMP = RGB(255, 150, 232), RGB(255, 226, 250), RGB(255, 206, 128)
local SCALE = { 0, 2, 4, 7, 9 }
local PETALS = { RGB(255, 166, 212), RGB(255, 200, 228), RGB(255, 236, 246) }

for name, p in {
	Claws = { Waist = V(-10), LArm = V(78, 0, -84), RArm = V(78, 0, 84), LElbow = V(74), RElbow = V(74), LLeg = V(18, 0, -17), RLeg = V(18, 0, 17), LKnee = V(-34), RKnee = V(-34), RootDrop = V(0.08) },
	Wings = { Waist = V(-4), LArm = V(0, 0, -100), RArm = V(0, 0, 100), LElbow = V(6), RElbow = V(6), LLeg = V(0, 0, -6), RLeg = V(0, 0, 6) },
	Shoe = { Waist = V(-40, 0, 8), LArm = V(-24, 0, -40), RArm = V(30, 0, 22), LElbow = V(20), RElbow = V(52), LLeg = V(66, 0, -8), LKnee = V(-96), RLeg = V(4, 0, 4), RKnee = V(-14) },
	Where = { Waist = V(4, 0, -6), LArm = V(22, 0, -40), RArm = V(22, 0, 40), LElbow = V(70), RElbow = V(70), LLeg = V(2, 0, -5), RLeg = V(-2, 0, 5) },
	Float = { Waist = V(8), LArm = V(-6, -58, -5), RArm = V(-13, 54, 5), LElbow = V(50), RElbow = V(42), LLeg = V(-6, 0, 2), RLeg = V(8, 0, -2), LKnee = V(-10), RKnee = V(-30) },
	Toes = { Waist = V(4), LArm = V(-8, 0, -34), RArm = V(-8, 0, 34), LElbow = V(16), RElbow = V(16), LLeg = V(-4, 0, -3), RLeg = V(16, 0, 3), LKnee = V(-8), RKnee = V(-38) },
} do
	for k, v in p do
		p[k] = if k == "RootDrop" then v else v * rad(1)
	end
	BodyPose.POSES["eclipse" .. name] = p
end

local function smooth(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end
local function out(u)
	u = math.clamp(u, 0, 1)
	return 1 - (1 - u) * (1 - u) * (1 - u)
end

-- c = what EventFilm has measured (see there)
function EventEclipse.Play(c)
	local State, K, foot, P, F, view = c.State, c.K, c.Foot, c.P, c.F, c.View
	local R = F:Cross(U)
	local L = K + LAST
	local film = nil
	local h = math.clamp(c.Tall / 3, 0.7, 1.4)
	local function at(f, r, u) -- to the light, to its right, up
		return foot + (F * f + R * r + U * u) * h
	end
	local function seen(f, r, u) -- a place for the lens, this side of whatever stands in the way
		local from, to = at(0, 0, 3.2), at(f, r, u)
		local hit = workspace:Raycast(from, to - from, c.Rays)
		return c.Over(if hit then from:Lerp(to, math.max(hit.Distance - 0.7, 1.5) / (to - from).Magnitude) else to)
	end
	local set = Instance.new("Folder")
	set.Name = "EventEclipse"
	set.Parent = FlightFilm.Room()
	local function part(size, color, cf, clear, neon)
		local p = Instance.new("Part")
		p.Size, p.Color, p.CFrame, p.Transparency, p.Material = size, color, cf, clear or 0, if neon then Enum.Material.Neon else Enum.Material.SmoothPlastic
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Parent = set
		return p
	end

	------------------------------------------------------------------------------------------------ the shadow of the moon

	local LONG, DEEP = 2000, 60 -- how far it reaches back, and down into the land
	local dusk = {} -- one behind the other and each a little lower: a soft edge in steps
	local STEPS = if FXKit.DeviceScale < 1 then 3 else 5
	for i = 1, STEPS do
		dusk[i] = part(V(2000, 265 - 140 * i / STEPS, LONG), RGB(12, 8, 32), CF(foot - U * 900), 0.8, true)
		dusk[i].Name = "Dusk"
	end
	local screen = workspace.CurrentCamera.ViewportSize
	local FAR = math.clamp(1000 / (0.9 * screen.X / math.max(screen.Y, 1)) - 250, 120, 420) -- it begins where its two ends lie outside the picture
	local eye2 = { seen(-16, 3, 8.2), seen(-15, 2, 7.4) } -- the lens on the lawn: its edge stops short of it
	local reach = 12 * h
	for _, e in eye2 do
		reach = math.min(reach, -(e - foot):Dot(F) - 0.364 * (e.Y - foot.Y) - 1)
	end
	local function edge(t) -- how far north of him it lies on the lawn, and how far up the valley it still is
		return 12 * h - 9.5 * h * smooth((t - PLAY) / (RUN - PLAY)) - (2.5 * h + reach) * math.clamp((t - RUN) / (ALL - RUN), 0, 1), FAR * math.max(1 - t / 1.85, 0) ^ 1.7
	end
	local function front(t)
		local near, far = edge(t)
		return foot + F * near - OUT * far
	end

	-- lamps: the posts on the hub's rim for once, and over the valley the balloons' burners and the windmills' roofs
	local lamps = {}
	local function lamp(top, near)
		local p = part(if near then V(1.7, 1.2, 1.7) else V(2.6, 2.6, 2.6), LAMP, CF(top), 1, true)
		local light = nil
		if near then
			light = Instance.new("PointLight")
			light.Color, light.Range, light.Brightness, light.Shadows, light.Enabled = LAMP, 30, 0, false, false
			light.Parent = p
		end
		local glow = if FXKit.T.glow then FXKit.emitter(p, { tex = FXKit.T.glow, life = NumberRange.new(8), size = NumberSequence.new(9), alpha = FXKit.fade(0.15, 0.03, 0.9), color = FXKit.cs(LAMP), locked = true }) else nil
		table.insert(lamps, { P = p, Light = light, Glow = glow, At = nil })
	end
	local rim = workspace:FindFirstChild("HubIsland")
	rim = rim and rim:FindFirstChild("Rim")
	for _, m in if rim then rim:GetChildren() else {} do
		if m.Name == "RimPost" and m:IsA("PVInstance") then
			lamp(m:GetPivot().Position + U * 4.5, true)
		end
	end
	local valley = workspace:FindFirstChild("SkyCorridor")
	valley = valley and valley:FindFirstChild("FloatingDecor")
	valley = valley and valley:FindFirstChild("Zone_1")
	for _, m in if valley then valley:GetChildren() else {} do
		local p = m:FindFirstChild("Basket") or m:FindFirstChild("Roof")
		if p and p:IsA("BasePart") then
			lamp(p.Position + U * (0.5 * p.Size.Y + 0.9), false)
		end
	end

	------------------------------------------------------------------------------------------------ his own shadow

	-- flat pieces on the lawn, one for each part of him, thrown toward the lens as the sun stands behind him: as long as the lawn is free and even
	local free = 11.5 * h
	do
		local low = workspace:Raycast(foot + U * h, -F * free, c.Rays)
		free = if low then low.Distance else free
		for d = 2, 11, 1.5 do
			local down = workspace:Raycast(foot - F * (d * h) + U * 3, U * -6, c.Rays)
			local step = if down then down.Position.Y - foot.Y else 1
			if step > 0.05 or step < -0.35 then
				free = math.min(free, d * h - 1)
				break
			end
		end
	end
	local slant = math.clamp(free / (7.6 * h), 0.4, 1.5)
	local under = workspace:Raycast(foot + U, U * -4, c.Rays)
	local lawn = if under then under.Instance.Color else RGB(88, 156, 62)
	local GLOOM = Color3.new(lawn.R * 0.36, lawn.G * 0.4, lawn.B * 0.52) -- the wings' own colours darken it further: his body gets half
	local pieces, casts, big = {}, {}, {}
	for _, p in c.Char:GetDescendants() do
		if p:IsA("BasePart") then
			if p.CastShadow then
				table.insert(casts, p) -- the engine's own shadow of him would lie elsewhere: its sun is not this one
			end
			if p.Transparency < 0.5 and p.Name ~= "HumanoidRootPart" and p.Size.Magnitude > 0.5 then
				table.insert(big, p)
			end
		end
	end
	table.sort(big, function(a, b) return a.Size.Magnitude > b.Size.Magnitude end)
	for i = 1, math.min(#big, if FXKit.DeviceScale < 1 then 36 else 60) do
		local p = big[i]:Clone()
		p:ClearAllChildren()
		if p:IsA("MeshPart") then
			p.TextureID = ""
		end
		p.Name, p.Color, p.Material, p.Transparency, p.LocalTransparencyModifier = "OwnShadow", if big[i].Parent == c.Char or big[i].Parent:IsA("Accessory") then GLOOM:Lerp(Color3.new(0, 0, 0), 0.5) else GLOOM, Enum.Material.SmoothPlastic, 1, 0
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Parent = set
		table.insert(pieces, { P = p, Of = big[i], Up = 0.05, Him = big[i].Parent == c.Char or big[i].Parent:IsA("Accessory") })
	end
	local n = { [true] = 0, [false] = 0 }
	for i = #pieces, 1, -1 do -- each at a height of its own, in one plane they flickered: his wings at the bottom, over them himself, his shoes lowest
		local q = pieces[i]
		q.Up = if q.Him then 0.15 + 0.013 * (n[true] % 24) else 0.04 + 0.013 * (n[false] % 8)
		n[q.Him] += 1
	end
	local function shadows(on)
		for _, p in casts do
			p.CastShadow = on
		end
	end
	local function thrown(v) -- onto the lawn, away from the sun
		return V(v.X, 0, v.Z) - F * (v.Y * slant)
	end
	local function lay(q, gone)
		local cf, s = q.Of.CFrame, q.Of.Size
		local a = { thrown(cf.XVector * s.X), thrown(cf.YVector * s.Y), thrown(cf.ZVector * s.Z) }
		local i, j, most = 1, 2, -1
		for _, ij in { { 1, 2 }, { 1, 3 }, { 2, 3 } } do
			local wide = math.abs(a[ij[1]]:Cross(a[ij[2]]).Y)
			if wide > most then
				i, j, most = ij[1], ij[2], wide
			end
		end
		if a[j].Magnitude > a[i].Magnitude then
			i, j = j, i
		end
		local k = 6 - i - j
		local main = a[i].Unit
		local side = U:Cross(main)
		if side:Dot(a[j]) < 0 then
			side = -side
		end
		local axes, size = {}, {}
		axes[i], axes[j] = main, side
		axes[k] = if (j - i) % 3 == 1 then main:Cross(side) else side:Cross(main)
		size[i] = a[i].Magnitude + 0.5 * math.abs(a[k]:Dot(main))
		size[j], size[k] = most / a[i].Magnitude + 0.5 * math.abs(a[k]:Dot(side)), 0.06
		local p = cf.Position - foot
		local spot = foot + thrown(p) + U * q.Up
		q.P.Size = V(size[1], size[2], size[3])
		q.P.CFrame = CFrame.fromMatrix(spot, axes[1], axes[2], axes[3])
		q.P.Transparency = if (spot - foot):Dot(F) > gone then 1 else 0 -- the edge has passed it
	end

	------------------------------------------------------------------------------------------------ petals of light: splinters of crystal, a dark and a light side, glowing edges

	local rnd = Random.new(4)
	local sets = ReplicatedStorage:FindFirstChild("Assets") and ReplicatedStorage.Assets:FindFirstChild("FilmSets")
	local shard = sets and sets:FindFirstChild("EventShard")
	local petals, parts, off, of, cfs = {}, {}, {}, {}, {}
	for i = 1, if FXKit.DeviceScale < 1 then 18 else 30 do
		local a, r = rnd:NextNumber(0, 6.283), 2.6 + 6.5 * math.sqrt(rnd:NextNumber())
		local g = { CF = CF(foot), A = a, R = r, High = rnd:NextNumber(2, 9.6), Yaw = rnd:NextNumber(0, 6.28), I = i, Near = V(rnd:NextNumber(-0.9, 0.9), rnd:NextNumber(0, 1), rnd:NextNumber(13, 34)) }
		local k, color = rnd:NextNumber(0.9, 1.4) * h, PETALS[i % 3 + 1]
		for _, d in if shard then shard:GetChildren() else {} do
			local p = d:Clone()
			p.Size, p.Color, p.CFrame = d.Size * (0.78 * k), if d.Material == Enum.Material.Neon then ROSE:Lerp(PALE, 0.5) else color, CF(foot)
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Transparency, p.Parent = true, false, false, false, false, 0, set
			table.insert(parts, p)
			table.insert(off, ANG(rad(90), 0, 0) * CF(d.Position * (0.78 * k)))
			table.insert(of, g)
		end
		table.insert(petals, g)
	end
	local E3 = V(P.X * 0.6, foot.Y + 107, -62) -- over the gate, whose roof ends at 103
	local function drift(t, dt, him)
		local x = t - K
		local eye = film and film.view.Position or foot
		local way = him + U * (2.1 * h) - eye
		local far = way.Magnitude
		way = way.Unit
		for _, g in petals do
			if x > SKY - K and x < HIM then -- before the lens over the gate they rise out of the land
				local n = g.Near
				g.CF = CF(V(E3.X, film.view.Position.Y, E3.Z) + R * (n.X * n.Z) + F * n.Z + U * (-0.26 * n.Z - 1 - 5 * n.Y + (6 + 4 * n.Y) * math.max(x, 0))) * ANG(0.9 * math.sin(1.1 * t + g.I), g.Yaw + 0.7 * t, 0.9 * math.cos(0.9 * t + 2 * g.I))
				continue
			end
			local up = smooth((x - FRONT - 0.02 * (g.R * (1 - math.cos(g.A)))) / 1.5)
			if x > HOME then
				up = 0.8 * (1 - smooth((x - HOME + 0.2 - 0.03 * (g.I % 8)) / 1.35))
			end
			g.A += 0.5 * up * dt
			local spot = at(g.R * math.cos(g.A), g.R * math.sin(g.A), 0.06 + g.High * up + 0.15 * math.sin(1.7 * t + g.I) * up)
			local aside = spot - eye
			local along = aside:Dot(way)
			aside -= way * along
			if along > 0 and along < far and aside.Magnitude < 1.5 * h then -- none before his face
				spot += aside.Unit * (1.5 * h - aside.Magnitude)
			end
			g.CF = CF(spot) * ANG(1.2 * math.sin(1.3 * t + g.I) * up, g.Yaw + 0.8 * t * up, 1.1 * math.cos(1.1 * t + 2 * g.I) * up)
		end
		for i, g in of do
			cfs[i] = g.CF * off[i]
		end
		workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
	end

	------------------------------------------------------------------------------------------------ him and the lens

	local AWAY = CFrame.lookAt(Vector3.zero, -F) -- his back to the sun
	local valley = c.Clear(E3 + U * 4, V(0, 0.466, -1), 16) -- over the gate the lens looks at the black sun, and nothing stands before it
	local sails = { Parts = {}, Fx = {} } -- the gate's mill turns right under that lens: the end of a blade looked in from below as an empty square
	for _, b in game:GetService("CollectionService"):GetTagged("SpinBlade") do
		if math.abs(b.Position.X) < 15 and (b.Position - E3).Magnitude < 75 then
			table.insert(sails.Parts, b)
		end
	end
	local function hero(t)
		local x = t - K
		if t < SKY then -- he waddles from foot to foot like something big
			local w = math.sin((t - PLAY) * 2 * math.pi / 0.56) * (1 - smooth((t - BIRD) / 0.2))
			return CF(P + R * (0.45 * h * w)) * AWAY * ANG(0, 0, rad(5 * w))
		elseif x < HOME then
			local up = smooth((x - FRONT) / 1.7)
			return CF(P + U * ((HIGH * up + 0.12 * math.sin(2 * t) * up) * h)) * AWAY * ANG(0, rad(24 + 170 * smooth((x - HIM + 0.1) / 1.6)), 0)
		end
		local down = 1 - smooth((x - HOME + 0.22) / (TOES - HOME + 0.22))
		return CF(P + U * (3.4 * h * down)) * c.Home * ANG(0, rad(-50 * down), 0)
	end
	local E1 = V(P.X * 0.5, foot.Y + 125, P.Z + 225)
	local function himLook()
		local p = hero(film.T).Position
		return p + U * (0.4 * h)
	end
	local function homeLook()
		return (hero(film.T).Position + U * (0.4 * h)):Lerp(view.Position + view.LookVector * 12, smooth((film.T - K - TOES + 0.1) / (LAST - TOES)))
	end
	local shots = {
		{ At = 0, Cam = { E1, E1 - V(0, 5, 14) }, Look = E1 + (F - U * 0.02) * 1000, Mm = { 13.2, 13.9 }, Ease = "Linear" },
		{ At = PLAY, Cam = eye2, Look = { at(-2.8, 0.2, 1.9), at(-2.3, 0.1, 2.3) }, Mm = { 22.5, 25 }, Hand = 0.12, Ease = "Linear" },
		{ At = SKY, Cam = { E3, E3 + U * 7 }, Look = E3 + CFrame.Angles(rad(14), 0, 0).LookVector * 400, Mm = { 23, 21.5 }, Ease = "Linear" },
		{ At = K + HIM, Cam = { seen(11, 5, 1.3), seen(10.8, 1.4, 3.2), seen(9.8, -2.4, 5) }, Look = himLook, Mm = { 25, 26 }, Hand = 0.1, Ease = "Linear" },
		{ At = K + HOME, Cam = { c.Low, view.Position }, Look = homeLook, Mm = { 26, c.Lens }, Ease = "InOut" },
	}

	------------------------------------------------------------------------------------------------ light, effects, sound

	local T = FXKit.T
	local function lit(color)
		local p, l = part(V(0.2, 0.2, 0.2), color, CF(foot), 1), Instance.new("PointLight")
		p.Name, l.Color, l.Brightness, l.Shadows = "EventLight", color, 0, false
		l.Parent = p
		return function(at_, range, bright)
			p.CFrame, l.Range, l.Brightness = CF(at_), range, bright
		end
	end
	local key, back = lit(PALE), lit(ROSE) -- from the lens' side, and from the ring's
	local field = part(V(70, 2, 60), PALE, CF(E3 + F * 34 - U * 20), 1) -- petals too far off to be more than specks
	local specks = if T.petal then FXKit.emitter(field, { tex = T.petal, life = NumberRange.new(3, 4.5), size = FXKit.seq({ 0, 0.9, 0.9, 0 }, 0.4), alpha = FXKit.fade(0, 0.1, 0.8), color = FXKit.cs(PETALS[1], PETALS[3]), speed = NumberRange.new(4, 9),
		spread = Vector2.new(12, 12), light = 0.25, influence = 0.5, spin = NumberRange.new(-70, 70), shape = Enum.ParticleEmitterShape.Box, rate = 34 * FXKit.DeviceScale }) else nil

	local cues = {}
	local function cue(t, q)
		q.At = t
		table.insert(cues, q)
	end
	local function wings(t, mode)
		cue(t, { Do = function() State.CineWings = mode end })
	end
	local function sound(t, name, opts)
		cue(t, { Sfx = name, Opts = opts })
	end
	sound(0.3, "SwellRush")
	wings(PLAY, "ride")
	wings(BIRD, "flare")
	sound(PLAY + 0.02, "ClothRush", { Volume = 0.45 })
	sound(PLAY + 0.14, "BodyThud", { Volume = 0.2 })
	sound(PLAY + 0.42, "BodyThud", { Volume = 0.2 })
	sound(BIRD, "FeatherFlutter", { Volume = 0.6 })
	sound(RUN - 0.1, "WhooshLow", { Volume = 0.7 })
	wings(ALL, nil)
	cue(SKY, { Do = function() FlightFilm.Light(DARK, 0.05) end })
	cue(K, { Do = function() FlightFilm.Light(NEW, 0.25) end })
	cue(K + 0.05, { Do = function()
		if specks then
			specks.Enabled = true
			specks:Emit(24 * FXKit.DeviceScale)
		end
	end })
	sound(K + 0.35, "SparkleRise", { Volume = 0.6 })
	wings(K + HIM, "ride")
	cue(K + HIM, { Do = function()
		field.Size, field.CFrame = V(16, 1, 16) * h, CF(foot - F * (4 * h))
		if specks then
			specks:Clear()
			specks.Speed, specks.Size = NumberRange.new(1.5, 3.5), FXKit.seq({ 0, 0.42, 0.42, 0 }, 0.4)
		end
	end })
	sound(K + FRONT + 0.05, "GlideShimmer", { For = HOME - FRONT, FadeOut = 0.5 })
	sound(K + FRONT + 0.15, "HarpGliss", { Volume = 0.55 })
	cue(K + HOME, { Do = function() -- before the player's camera they sink, and none of them between him and the lens
		field.Size, field.CFrame = V(18, 8, 12) * h, CFrame.lookAt(foot, foot + c.Home.LookVector) * CF(0, 6 * h, 5 * h)
		if specks then
			specks.Enabled = false
			specks:Clear()
			specks.Speed, specks.Size, specks.Transparency = NumberRange.new(-5, -2.5), FXKit.seq({ 0.6, 0.75, 0.75, 0 }, 0.3), FXKit.fade(0, 0.02, 0.85)
			specks:Emit(36 * FXKit.DeviceScale)
		end
	end })
	cue(K + HOME + 0.25, { Do = function()
		FlightFilm.Day(0, 1.1)
		shadows(true)
	end })
	wings(K + HOME, "hover")
	sound(K + HOME + 0.2, "FeatherFlutter", { Volume = 0.5 })
	sound(K + TOES, "LandingChime", { Volume = 0.45 })
	wings(K + TOES, nil)

	------------------------------------------------------------------------------------------------ every frame

	local function eyes(t)
		local x = t - K
		if t < PLAY + 0.25 or t > US and t < SKY then
			return film.view.Position
		elseif t < SHOE then
			return at(-13, 0, 0)
		elseif t < SKY then
			return at(-1.4, -0.6, 0)
		elseif x < HOME then
			return if x < 1.9 then hero(t).Position + (F + U * 0.466) * 30 else film.view.Position -- the ring, then us
		end
		return if x < TOES + 0.12 then view.Position elseif x < TOES + 0.5 then foot + c.Home.LookVector * (2.4 * h) else view.Position
	end
	local up = {}
	local note, ping = 0, -1
	film = FlightFilm.Play({
		Name = "SkyEvent",
		Mode = "Default",
		Hold = true,
		NoSigns = true,
		Alone = true,
		Busy = "SkyEvent",
		Skip = L - 0.02,
		Film = { Length = L, Shots = shots, Cues = cues },
		Step = function(f, dt)
			local t, x = f.T, f.T - K
			dt *= f.Speed
			local me = hero(t)
			c.Put(me)
			drift(t, dt, me.Position)
			valley.Step()
			valley.Hide(t > SKY and x < HIM)
			FlightFilm.Hide(sails, t > SKY and x < HIM)
			local q = front(t)
			if t < SKY then
				local _, far = edge(t)
				for i, p in dusk do
					p.Transparency = (if t < PLAY then 0.45 else 0.64) ^ (1 / STEPS) -- what they let through together; the sky itself grows dark from here on
					p.CFrame = CLIMB + (q - OUT * (LONG / 2 + (i - 1) * (2 + 0.05 * far) * 3 / STEPS) + CLIMB.YVector * (p.Size.Y / 2 - DEEP))
				end
				if t > PLAY - 0.1 then
					local gone = edge(t)
					for _, s in pieces do
						lay(s, gone)
					end
				end
			elseif dusk[1].Parent then -- the cut: from here on the whole land is dark
				for _, p in dusk do
					p:Destroy()
				end
				for _, s in pieces do
					s.P:Destroy()
				end
			end
			for _, l in lamps do
				local on = 1
				if not l.At then
					if t < SKY and (l.P.Position - q):Dot(OUT) > 0 then
						continue
					end
					l.At = t + (if t < SKY then math.abs(l.P.Position.X - P.X) / 330 else -1)
				end
				on = out((t - l.At) / 0.16) * (1 - smooth((x - HOME - 0.3) / 0.6))
				if not l.Light and t > SKY and x < HIM and (l.P.Position - E3).Unit:Dot(V(0, 0.466, -1).Unit) > 0.93 then
					on = 0 -- what it hangs on is out of the way of the black sun just now
				end
				l.P.Transparency = 1 - 0.98 * on
				if l.Light then
					l.Light.Enabled, l.Light.Brightness = on > 0, 3.4 * on
				end
				local wide = if on <= 0 then 0 elseif t < PLAY then 17 elseif l.Light then 9 else 13 -- its glow is large from afar
				if l.Glow and l.Wide ~= wide then
					if not l.Wide and t < SKY and t - ping > 0.09 then -- a note for each, up the scale, one for two that light up together
						State.PlaySfx("HarpNote", { Volume = 0.26, Pitch = 0.75 * 2 ^ (SCALE[note % 5 + 1] / 12 + note // 5) })
						note, ping = math.min(note + 1, 7), t
					end
					l.Wide = wide
					l.Glow:Clear()
					if wide > 0 then
						l.Glow.Size = NumberSequence.new(wide)
						l.Glow:Emit(if t < PLAY then 2 else 1)
					end
				end
			end
			if t < SKY then -- a little light from the lens' side: his face stays there when the sun has gone
				key(at(-6, 1.5, 4.5), 18 * h, 0.6 + 2.4 * smooth((t - RUN) / 0.3))
			elseif x < HIM then -- on the petals before the lens
				key(f.view.Position + F * 4, 44, 2.6 * smooth(x / 0.4))
			else
				local on = 1 - smooth((x - HOME) / 0.9)
				local front = if x < HOME then F * 6 + R * 2 + U * 2.5 else c.Home.LookVector * 6 + U * 3
				key(me.Position + front * h, 20 * h, 3 * on)
				back(me.Position + (if x > HOME then F * 5 + U * 2.5 else R * -4 + U * 4) * h, 16 * h, 4 * on)
				if x > HOME then
					FlightFilm.Lamp()
				end
			end
		end,
		Body = function(f, dt, rig)
			local t, x = f.T, f.T - K
			local function go(name, w)
				if w > 0 then
					BodyPose.Apply(rig, BodyPose.Get(name, rig), math.min(w, 1), up)
				end
			end
			table.clear(up)
			go("stand", 1)
			if t < SKY then
				local w = math.sin((t - PLAY) * 2 * math.pi / 0.56)
				local claw = 1 - smooth((t - BIRD) / 0.16)
				-- he lifts one leg, then the other, and paws with the arm on that side; then he flaps
				up.LLeg, up.LKnee = V(34 * math.max(w, 0), 0, 0) * rad(claw), V(-52 * math.max(w, 0), 0, 0) * rad(claw)
				up.RLeg, up.RKnee = V(34 * math.max(-w, 0), 0, 0) * rad(claw), V(-52 * math.max(-w, 0), 0, 0) * rad(claw)
				up.LElbow, up.RElbow = V(-38 * math.max(w, 0), 0, 0) * rad(claw), V(-38 * math.max(-w, 0), 0, 0) * rad(claw)
				go("eclipseClaws", 1)
				table.clear(up)
				local flap = 30 * math.sin((t - BIRD) * 2 * math.pi * 3.2)
				up.LArm, up.RArm = V(0, 0, -flap) * rad(1), V(0, 0, flap) * rad(1)
				go("eclipseWings", 1 - claw)
				table.clear(up)
				go("eclipseShoe", smooth((t - SHOE + 0.1) / 0.18))
				go("eclipseWhere", smooth((t - US + 0.06) / 0.16))
			elseif x < HOME then
				go("eclipseWhere", 1 - smooth((x - HIM) / 0.4))
				go("eclipseFloat", smooth((x - HIM - 0.1) / 0.7))
			else
				go("eclipseFloat", 1)
				go("eclipseToes", smooth((x - HOME) / 0.4))
				go("crouchSmall", 0.35 * smooth((x - TOES + 0.02) / 0.1) * (1 - smooth((x - TOES - 0.12) / 0.2)))
				go("stand", smooth((x - TOES - 0.08) / 0.3))
			end
			if t < SKY or x > TOES then
				BodyPose.Ground(rig)
			end
			c.Watch(rig, eyes(t), dt * f.Speed * 13, 44, 44)
		end,
		Done = function()
			shadows(true)
			valley.Hide(false)
			FlightFilm.Hide(sails, false)
			set:Destroy()
			c.Land()
		end,
	})
	if not film then
		set:Destroy()
		return nil
	end
	shadows(false)
	return film
end

return EventEclipse
