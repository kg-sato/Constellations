--!nocheck
-- TierAura (client): what a pet's rarity does to the world round it, in a pen and in flight (docs/FILM_PLAN.md, the tier
-- table, "In the world"). Every tier leaves its own mark, so it can be told from 40 studs away without its colours:
--   Common a puff of dust under a hop        Uncommon leaves thrown up where it lands     Rare its steps splash
--   Epic bolts between its feet and ears     Legendary a shaft of sun, gold footprints    Mythic wings of fire at rest, embers
--   Sacred bits of church window hop up      Divine a small sun, burning wheel tracks     Celestial moons, flowers of the night
--   Eternal after-images, a clock's hands    Cosmic stones float by, a tail of stars       Supreme prism shards, crystal in the grass
--   Secret the ground cracks under its feet, and the pet itself flickers out for an instant
--   Ascended feathers leave the grass where it trod and go up, two ribbons of light behind its shoulders
--   Primordial its steps break the ground into black plates with fire between them, basalt stands up behind it
-- and now and then a short flourish (`show`). In the air the same things trail behind it, and only there Cosmic wears a ring.
-- The owner, 2026-12-22: a pen is free to roam. So in a pen nothing closes round a pet, on the grass or in the air, and
-- nothing has a place of its own on the ground. What touches the ground comes up where the pet has just walked, in an uneven
-- strip no wider than the pet, never past the fence (`keep`), and has gone back into the grass some steps later. What flies
-- stays close to the pet's sides (`orbit`) and under its head or behind its back, so every name can be read; and where more
-- than four auras share a pen, half of the light is left out (`packed`).
--   TierAura.Watch(folder)                pets whose models come and go under `folder` get their aura by themselves
--   TierAura.Add(model, rarity?) -> aura  one pet; the model's pivot is at its feet. It ends when the model is destroyed
--   TierAura.Flourish(model)              starts the pet's flourish now
--   TierAura.Arrive(plot, rarity)         a Cosmic pet or a rarer one comes to a pen: its world opens in the sky over it,
--                                         for everybody in the hub, and goes into the pet (Watch calls it)
-- The pet is only read (where it is, how it moves), so nothing here has to be told about steps, hops or rests; only its own
-- white lamps are turned down (LAMP). One loop on RenderStepped, after the pets' own Heartbeat. Only the FULL nearest pets in
-- view move every frame and throw particles; the others keep what they wear, a third of them a frame; at OUT studs
-- everything has faded.
-- The pictures: tools/art/tier_aura_paint.py. The solid things: tools/art/tier_bits.py (Assets.RevealWorlds.TierBits).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local WorldConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WorldConfig"))

local TierAura = {}

local TOUCH = UserInputService.TouchEnabled
local FULL = if TOUCH then 5 else 12
local EVENTS, FADE, OUT = 60, 80, 115 -- studs: particles and flourishes, where the marks begin to fade, where they are gone
local TAU = 2 * math.pi
local sin, cos, floor, clamp, max, min = math.sin, math.cos, math.floor, math.clamp, math.max, math.min
local V3, CF, ANG = Vector3.new, CFrame.new, CFrame.Angles
local WHITE = Color3.new(1, 1, 1)
local rng = Random.new()
local budget = FXKit.budget(if TOUCH then 160 else 420, 160)

local function rgb(r, g, b)
	return Color3.fromRGB(r, g, b)
end
local function tex(name)
	return FXKit.tex(name) or ""
end
local function ease(u) -- slow, fast, slow
	return u * u * (3 - 2 * u)
end
local function out(u) -- fast, then slow
	return 1 - (1 - u) ^ 3
end
local function hump(u, a, b) -- 0 -> 1 by a, 1 until b, -> 0 at 1
	return if u < a then ease(u / a) elseif u > b then ease((1 - u) / (1 - b)) else 1
end

local home: Folder? = nil
local function host()
	if not home or not home.Parent then
		local f = Instance.new("Folder")
		f.Name = "TierAuraFX"
		f.Parent = workspace
		home = f
	end
	return home
end
local function part(size)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency, p.Size, p.CFrame = 1, size or Vector3.one, CF(0, -500, 0)
	p.Parent = host()
	return p
end

-- everything that moves this frame goes to the engine in one call
local mp, mc = {}, {}
local function move(p, cf)
	local n = #mp + 1
	mp[n], mc[n] = p, cf
end
local PARK = CF(0, -500, 0)

-- particles --------------------------------------------------------------------------------------------------------
-- one emitter for each kind and size step, shared by every pet; it jumps to where it is needed and throws a few

local NR, seq, seqT, fade, cs = NumberRange.new, FXKit.seq, FXKit.seqT, FXKit.fade, FXKit.cs
local FLAT, UPRIGHT = Enum.ParticleOrientation.VelocityPerpendicular, Enum.ParticleOrientation.FacingCameraWorldUp
-- The hub's lawn is nearly white in its light: light that adds itself vanishes there, and pictures lit by it wash out. So
-- the painted ones keep their own colours (light 0, influence 0) and their dark edges. The engine draws a particle's
-- square twice as wide as its Size (measured beside a part of known width, 2026-12-22), and a painting fills about 0.85 of
-- its square: what stands on the ground or has to fit a pet is placed by that.
local SPEC = {
	puff = function(k) -- dust
		return { tex = tex("aura_puff_fb"), book = "once", light = 0, brightness = 1.4, color = cs(rgb(255, 253, 246), rgb(255, 242, 218)), rot = NR(-24, 24), life = NR(0.75, 1.1), size = seq({ 1.6 * k, 2.7 * k, 3.1 * k }, 0.2),
			alpha = seqT({ 0, 0, 0.55, 0.05, 1, 1 }), speed = NR(3.6 * k, 5.2 * k), drag = 4.5, spread = Vector2.new(10, 10), accel = V3(0, 1.2 * k, 0) }
	end,
	cloud = function(k) -- the same in the sky: a scrap of cloud
		return { tex = tex("aura_puff_fb"), book = "once", light = 0.1, color = cs(WHITE, rgb(198, 220, 255)), life = NR(0.9, 1.2), size = seq({ 1.2 * k, 2.2 * k, 2.6 * k }, 0.2),
			alpha = seqT({ 0, 0, 0.55, 0.1, 1, 1 }), speed = NR(3 * k, 4 * k), spread = Vector2.new(10, 10) }
	end,
	leaf = function(k)
		return { tex = tex("aura_leaf_fb"), book = "loop", fps = NR(11, 18), light = 0, life = NR(1.3, 2.1), size = seq({ 1.2 * k, 1.2 * k, 0.8 * k }, 0.2), alpha = seqT({ 0, 0, 0.75, 0, 1, 1 }),
			speed = NR(5 * k, 9.5 * k), drag = 2.6, spread = Vector2.new(24, 24), accel = V3(0, -5.5 * k, 0), spin = NR(-80, 80) }
	end,
	gold = function(k)
		return { tex = tex("aura_leafgold_fb"), book = "loop", fps = NR(11, 18), light = 0, color = cs(rgb(255, 214, 150)), life = NR(1.3, 2.1), size = seq({ 1.05 * k, 1.05 * k, 0.7 * k }, 0.2), alpha = seqT({ 0, 0, 0.75, 0, 1, 1 }),
			speed = NR(5 * k, 9.5 * k), drag = 2.6, spread = Vector2.new(30, 30), accel = V3(0, -5.5 * k, 0), spin = NR(-80, 80) }
	end,
	splash = function(k)
		return { tex = tex("aura_splash_fb"), book = "once", light = 0, color = cs(rgb(176, 212, 255)), life = NR(0.62), size = seq({ 2.4 * k }), alpha = seqT({ 0, 0.05, 0.75, 0.15, 1, 1 }), rot = NR(0), orient = UPRIGHT, speed = NR(0.001), spread = Vector2.zero }
	end,
	puddle = function(k) -- what a splash leaves; it dries
		return { tex = tex("aura_puddle"), book = "pick", grid = 2, light = 0, life = NR(2.2, 3.2), size = seqT({ 0, 0.5 * k, 0.07, 1.7 * k, 1, 1.7 * k }), alpha = seqT({ 0, 0.1, 0.5, 0.15, 1, 1 }), orient = FLAT, speed = NR(0.001), spread = Vector2.zero }
	end,
	drop = function(k)
		return { tex = tex("vfx_glow"), light = 0, color = cs(rgb(64, 156, 255), rgb(20, 88, 230)), life = NR(0.45, 0.7), size = seq({ 0.30 * k, 0.26 * k, 0.1 * k }, 0.3), alpha = seq({ 0, 0, 0.4 }), speed = NR(6 * k, 11 * k), spread = Vector2.new(32, 32), accel = V3(0, -34 * k, 0) }
	end,
	spark = function(k)
		return { tex = tex("vfx_lightning_fb"), book = "random", fps = NR(24, 30), color = cs(WHITE, rgb(196, 130, 255)), life = NR(0.12, 0.2), size = seq({ 1.1 * k, 0.8 * k }, 0.2), alpha = seq({ 0, 0.3 }), speed = NR(0), brightness = 2 }
	end,
	paw = function(k)
		return { tex = tex("aura_paw"), light = 0.1, life = NR(4.5), size = seqT({ 0, 1.7 * k, 0.03, 1.25 * k, 1, 1.25 * k }), alpha = seqT({ 0, 0, 0.5, 0, 1, 1 }), orient = FLAT, speed = NR(0.001), spread = Vector2.zero, rot = NR(0) }
	end,
	lift = function(k) -- the same print once it leaves the grass: it rises, turning, and is gone below the name
		return { tex = tex("aura_paw"), light = 0.1, life = NR(1.3, 1.9), size = seqT({ 0, 1.2 * k, 0.25, 1.6 * k, 0.8, 1.3 * k, 1, 0.4 * k }), alpha = seqT({ 0, 0, 0.7, 0, 1, 1 }), speed = NR(2.6 * k, 4.2 * k), drag = 1.1, spread = Vector2.new(9, 9), rot = NR(-25, 25), spin = NR(-70, 70) }
	end,
	dust = function(k) -- gold dust standing in the shaft of sun
		return { tex = tex("vfx_twinkle_fb"), book = "loop", color = cs(rgb(255, 246, 200), rgb(255, 196, 60)), life = NR(1.4, 2.4), size = seq({ 0.15 * k, 0.5 * k, 0.2 * k }, 0.4), alpha = fade(0, 0.3, 0.6), speed = NR(0.3 * k, 1.1 * k), spread = Vector2.new(30, 30), accel = V3(0, 0.5 * k, 0) }
	end,
	flame = function(k)
		return { tex = tex("aura_flame_fb"), book = "loop", fps = NR(18, 24), light = 0, life = NR(0.55, 0.9), size = seq({ 0.8 * k, 1.5 * k, 0.4 * k }, 0.2), alpha = seqT({ 0, 0.3, 0.12, 0, 0.7, 0, 1, 1 }), rot = NR(-12, 12), speed = NR(0.8 * k, 2 * k), spread = Vector2.new(12, 12), accel = V3(0, 2.4 * k, 0) }
	end,
	ember = function(k)
		return { tex = tex("aura_flame_fb"), book = "loop", fps = NR(18, 26), light = 0, life = NR(0.9, 1.7), size = seq({ 0.34 * k, 0.26 * k, 0 }, 0.4), alpha = seq({ 0, 0, 0.3 }), rot = NR(-30, 30), spin = NR(-60, 60), speed = NR(1 * k, 3 * k), drag = 1, spread = Vector2.new(50, 50), accel = V3(0, 2.6 * k, 0) }
	end,
	feather = function(k)
		return { tex = tex("aura_feather_fb"), book = "loop", fps = NR(7, 10), light = 0.05, influence = 0.5, life = NR(3.2, 4.4), size = seq({ 0.5 * k, 1.1 * k, 1.1 * k, 0.9 * k }, 0.15), alpha = fade(0, 0.1, 0.7), rot = NR(-40, 40), spin = NR(-26, 26), speed = NR(0.5 * k, 1.5 * k), drag = 0.8, spread = Vector2.new(46, 46), accel = V3(0, -0.8 * k, 0), zoff = -0.8 * k }
	end,
	haze = function(k)
		return { tex = tex("vfx_wisp"), light = 0.35, color = cs(rgb(255, 206, 120), rgb(255, 140, 50)), life = NR(1.1, 1.7), size = seq({ 1.2 * k, 2 * k, 2.6 * k }, 0.2), alpha = seqT({ 0, 1, 0.3, 0.72, 0.6, 0.78, 1, 1 }), rot = NR(-14, 14), spin = NR(-16, 16), speed = NR(1.6 * k, 2.8 * k), spread = Vector2.new(8, 8) }
	end,
	star = function(k)
		return { tex = tex("vfx_twinkle_fb"), book = "loop", color = cs(WHITE, rgb(170, 190, 255)), life = NR(1.2, 2.2), size = seq({ 0.1 * k, 0.5 * k, 0.1 * k }, 0.4), alpha = fade(0, 0.25, 0.6), speed = NR(0.8 * k, 1.8 * k), spread = Vector2.new(14, 14) }
	end,
	sand = function(k)
		return { tex = tex("vfx_glow"), light = 0.6, color = cs(rgb(255, 236, 170), rgb(255, 150, 90)), life = NR(1.1, 1.6), size = seq({ 0.2 * k, 0.17 * k, 0.05 * k }, 0.3), alpha = seqT({ 0, 0, 0.7, 0.2, 1, 1 }), speed = NR(2.6 * k, 3.6 * k), spread = Vector2.new(3, 3), accel = V3(0, 0.6 * k, 0) }
	end,
	fall = function(k) -- star dust that is pulled in toward the pet
		return { tex = tex("vfx_star4"), light = 0.2, color = cs(rgb(170, 140, 255), rgb(255, 96, 240)), life = NR(0.8, 1.1), size = seq({ 0, 0.42 * k, 0.12 * k }, 0.4), alpha = fade(0, 0.3, 0.8), speed = NR(2.6 * k, 3.4 * k), spread = Vector2.new(6, 6), spin = NR(-90, 90) }
	end,
	comet = function(k) -- the tail of stars a Cosmic pet draws on foot: painted, or the lawn would swallow it
		return { tex = tex("vfx_star4"), light = 0, color = cs(rgb(236, 120, 255), rgb(140, 66, 255), rgb(58, 60, 236)), life = NR(0.5, 0.9), size = seq({ 0.85 * k, 0.6 * k, 0 }, 0.45), alpha = seq({ 0, 0, 0.2 }), speed = NR(0.2 * k, 0.9 * k), spread = Vector2.new(50, 50), spin = NR(-140, 140) }
	end,
	nova = function(k) -- the same stars thrown out when it lets go
		return { tex = tex("vfx_star4"), light = 0.1, color = cs(rgb(255, 170, 250), rgb(176, 70, 255), rgb(70, 60, 236)), life = NR(0.5, 0.85), size = seq({ 0.5 * k, 1.0 * k, 0 }, 0.35), alpha = seq({ 0, 0, 0.2 }), speed = NR(5 * k, 10 * k), drag = 3.2, spread = Vector2.new(30, 30), spin = NR(-160, 160) }
	end,
	glint = function(k)
		return { tex = tex("vfx_star4"), life = NR(0.3, 0.5), size = seqT({ 0, 0, 0.3, 1.5 * k, 1, 0 }), alpha = seq({ 0, 0, 0.3 }), speed = NR(0), spin = NR(60, 120), brightness = 1.6 }
	end,
	rift = function(k) -- the ground gives way under a step and heals behind it (k = 1: a pet 5 studs long, so half its length)
		return { tex = tex("aura_rift"), book = "once", light = 0, life = NR(0.75, 1), size = seq({ 1.75 * k }), alpha = seq({ 0, 0 }), orient = FLAT, speed = NR(0.001), spread = Vector2.zero, rot = NR(-30, 30) }
	end,
	chasm = function(k) -- and under all of it where it stands or comes down
		return { tex = tex("aura_rift"), book = "once", light = 0, life = NR(1.15, 1.45), size = seq({ 2.4 * k }), alpha = seq({ 0, 0 }), orient = FLAT, speed = NR(0.001), spread = Vector2.zero, rot = NR(-24, 24) }
	end,
	tear = function(k) -- the same in the sky behind it
		return { tex = tex("aura_rift"), book = "once", light = 0, life = NR(0.9, 1.2), size = seq({ 1.4 * k, 1.7 * k }), alpha = seq({ 0, 0 }), orient = FLAT, speed = NR(0.001), spread = Vector2.zero, rot = NR(-50, 50) }
	end,
	seam = function(k) -- and in the air where a Secret pet has just walked, standing
		return { tex = tex("aura_rift"), book = "once", light = 0, life = NR(0.9, 1.3), size = seq({ 1.4 * k, 1.75 * k }), alpha = seq({ 0, 0 }), orient = UPRIGHT, speed = NR(0.001), spread = Vector2.zero, rot = NR(-38, 38) }
	end,
	rise = function(k) -- a feather that lets go of the grass and goes up; pale blue, or the white lawn would swallow it
		return { tex = tex("aura_feather_fb"), book = "loop", fps = NR(7, 10), light = 0.05, influence = 0, color = cs(rgb(176, 206, 255), rgb(232, 242, 255)), life = NR(2.2, 3), size = seq({ 0.3 * k, 1.15 * k, 0.7 * k }, 0.25), alpha = fade(0, 0.15, 0.6),
			rot = NR(-60, 60), spin = NR(-34, 34), speed = NR(0.2 * k, 0.7 * k), drag = 0.5, spread = Vector2.new(20, 20), accel = V3(0, 1.5 * k, 0) }
	end,
	cinder = function(k) -- a glowing crumb that rock spits out (Mythic's `ember` is a tongue of flame)
		return { tex = tex("vfx_ember"), light = 0.1, color = cs(rgb(255, 206, 110), rgb(255, 110, 24), rgb(150, 26, 6)), life = NR(1, 1.7), size = seq({ 0.4 * k, 0.32 * k, 0 }, 0.4), alpha = seq({ 0, 0, 0.2 }), rot = NR(0, 360), spin = NR(-140, 140), speed = NR(1.5 * k, 3.6 * k), drag = 1.2, spread = Vector2.new(46, 46), accel = V3(0, 1.8 * k, 0) }
	end,
	scorch = function(k) -- black plates break up under a step, burn, cool and sink away (k = 1: a pet 5 studs long)
		return { tex = tex("aura_magma"), book = "once", light = 0, influence = 0, life = NR(1.5, 2), size = seq({ 2 * k }), alpha = seq({ 0, 0 }), orient = FLAT, speed = NR(0.001), spread = Vector2.zero, rot = NR(-26, 26) }
	end,
	maw = function(k) -- and under all of it where it stands or comes down
		return { tex = tex("aura_magma"), book = "once", light = 0, influence = 0, life = NR(2, 2.4), size = seq({ 2.7 * k }), alpha = seq({ 0, 0 }), orient = FLAT, speed = NR(0.001), spread = Vector2.zero, rot = NR(-20, 20) }
	end,
	slit = function(k) -- across the air, before an eye opens in it
		return { tex = tex("aura_rift"), book = "once", light = 0, life = NR(0.32), size = seq({ 2.9 * k }), alpha = seq({ 0, 0 }), orient = UPRIGHT, speed = NR(0.001), spread = Vector2.zero, rot = NR(87, 93), zoff = -0.6 }
	end,
	slip = function(k) -- a torn line of picture
		return { tex = tex("vfx_streak"), light = 0, color = cs(rgb(44, 240, 222), rgb(0, 150, 142)), life = NR(0.08, 0.17), size = seq({ 1.5 * k, 1.9 * k }, 0.3), squash = seq({ -1.2 }), alpha = seq({ 0, 0.4 }), rot = NR(0), speed = NR(4 * k, 22 * k), spread = Vector2.new(4, 4) }
	end,
	funnel = function(k)
		return { tex = tex("aura_funnel_fb"), book = "loop", fps = NR(17), light = 0, influence = 0.3, color = cs(WHITE, rgb(208, 178, 255)), life = NR(1.7), size = seqT({ 0, 1.5 * k, 0.25, 6.4 * k, 0.8, 7 * k, 1, 3 * k }), alpha = seqT({ 0, 1, 0.15, 0.1, 0.75, 0.15, 1, 1 }), rot = NR(0), orient = UPRIGHT, speed = NR(0) }
	end,
}
SPEC.plume = function(k) -- the feathers of a flight: white whatever light they pass
	local o = SPEC.feather(k)
	o.influence, o.light = 0, 0.2
	return o
end
local thrower = nil
local books = {}
local GLOW = { dust = true, haze = true, star = true, sand = true, fall = true, glint = true, spark = true, slip = true }
local whose, skip = nil, false -- the pet whose turn it is
local lens = Vector3.zero -- where the camera is. A player's own pet stands right before it: nothing of an aura may fill the picture
local FLOATS = { dust = true, haze = true, star = true, fall = true, glint = true, ember = true, cinder = true, feather = true, rise = true, sand = true } -- what stays in the air: a player who runs would meet it with the camera
local THIN = { rift = true, chasm = true, scorch = true, maw = true, paw = true, puddle = true, slip = true, slit = true } -- flat on the ground, or a line
local function emit(kind, k, cf, n)
	local by = whose and whose.by
	if by and FLOATS[kind] then
		if whose.sp > 3 then
			return
		end
		k *= if kind == "glint" or kind == "ember" or kind == "cinder" then 0.6 else 1
	end
	if whose and not whose.low and (whose.sp or 0) > 40 then -- a flight leaves it behind at once: a streak past the camera (`wake` flies along)
		return
	end
	if whose and whose.packed and GLOW[kind] then -- every second throw of light: ten of them at once would bleach the pen
		skip = not skip
		if skip then
			return
		end
	end
	n = FXKit.take(budget, max(1, n * FXKit.DeviceScale))
	if n <= 0 then
		return
	end
	local b = clamp(floor(k * 2 + 0.5), 1, 6)
	local row = books[kind]
	if not row then
		row = {}
		books[kind] = row
	end
	local x = row[b]
	if not x then
		if not thrower then
			thrower = part()
			thrower.CFrame = CFrame.identity
		end
		local a = Instance.new("Attachment")
		a.Parent = thrower
		x = { a = a, e = FXKit.emitter(a, SPEC[kind](b / 2)), big = 0 }
		for _, q in x.e.Size.Keypoints do
			x.big = max(x.big, q.Value)
		end
		row[b] = x
	end
	-- not before the lens; and beside a player nothing that would take four tenths of the picture's height
	if (cf.Position - lens).Magnitude < (if by and not THIN[kind] then max(3, 3.2 * x.big) else 3) then
		return
	end
	x.a.WorldCFrame = if kind == "puff" then cf + V3(0, 0.4 * b, 0) else cf -- a puff stands on the ground, or the lawn cuts it in half
	x.e:Emit(n)
end
-- n throws out from under the pet, as uneven as chance makes them, each leaning about `lean` radians from straight up
local function scatter(kind, k, at, n, r0, lean, each)
	for _ = 1, n do
		local a, r = rng:NextNumber() * TAU, r0 * rng:NextNumber(0.15, 1)
		emit(kind, k, CF(at.X + sin(a) * r, at.Y, at.Z + cos(a) * r) * ANG(0, a + rng:NextNumber(-0.5, 0.5), 0) * ANG(lean * rng:NextNumber(0.6, 1.1), 0, 0), each or 1)
	end
end

-- a flight leaves whatever is thrown into the world behind the camera at once, so in the air a pet throws its things
-- backward from a part that flies with it: the same wake at every speed. x, y, z: shares of its half length and height
local function wake(a, kind, k, x, y, z, n)
	n = FXKit.take(budget, max(1, n * FXKit.DeviceScale))
	if n <= 0 then
		return
	end
	local w = a.it.wake
	if not w then
		w = { p = part(), e = {} }
		a.it.wake = w
	end
	local e = w.e[kind]
	if not e then
		local at = Instance.new("Attachment")
		at.Parent = w.p
		local o = SPEC[kind](k)
		o.locked, o.accel, o.drag, o.spread = true, V3(0, 0, 0), 0, if o.orient == FLAT or o.orient == UPRIGHT then Vector2.zero else Vector2.new(9, 9)
		if o.orient == FLAT then -- what lies on the ground faces the camera here: the pet leans far forward with its player, so across its throw one would see the edge
			o.orient = nil
		end
		local v = min(k, 1.3)
		o.speed = NR(9 * v, 12 * v)
		o.life = NR(min(o.life.Min, 1.08 / v), min(o.life.Max, 1.35 / v)) -- 16 studs at most: it is gone before the camera, or a print would fill the picture
		o.light = min(o.light or 1, 0.3) -- before the bright sky light that adds itself is only white
		e = { a = at, e = FXKit.emitter(at, o) }
		w.e[kind] = e
	end
	e.a.CFrame = CF(x * a.r, y * a.h, z * a.r) * ANG(math.pi / 2, 0, 0)
	e.e:Emit(n)
end

-- pictures that lie on the ground (or stand, or face the sky) ---------------------------------------------------------

local function quad(name, both)
	local p = part(V3(1, 0.05, 1))
	local q = { p = p, d = {}, a = 0, s = 0 }
	for _, face in if both then { Enum.NormalId.Top, Enum.NormalId.Bottom } else { Enum.NormalId.Top } do
		local d = Instance.new("Decal")
		d.Face, d.Texture, d.Transparency = face, tex(name), 1
		d.Parent = p
		table.insert(q.d, d)
	end
	return q
end
-- the engine shows a Top decal turned half round (its top edge at +Z); with this turn a picture's right is the part's +X
-- and its top is -Z. A Bottom decal is then its mirror image
local HALF = ANG(0, math.pi, 0)
local function lay(q, cf, size, alpha, sizeZ)
	if alpha < 0.02 then
		if q.a > 0 then
			q.a = 0
			for _, d in q.d do
				d.Transparency = 1
			end
			move(q.p, PARK)
		end
		return
	end
	if math.abs(alpha - q.a) > 0.012 then
		q.a = alpha
		for _, d in q.d do
			d.Transparency = 1 - alpha
		end
	end
	if math.abs(size - q.s) > 0.03 then
		q.s = size
		q.p.Size = V3(size, 0.05, sizeZ or size)
	end
	move(q.p, cf * HALF)
end

-- solid things: a clone of a TierBits piece, turned about its own middle
local function bit(name)
	local src = ReplicatedStorage:FindFirstChild("Assets")
	src = src and src:FindFirstChild("RevealWorlds")
	src = src and src:FindFirstChild("TierBits")
	src = src and src:FindFirstChild(name)
	if not src then
		return nil
	end
	local p = src:Clone()
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency, p.CFrame = 1, PARK
	p.Parent = host()
	return { p = p, size = src.Size, pv = p:GetAttribute("Pivot") or Vector3.zero, a = 0, s = 0 }
end
local function put(b, cf, scale, alpha)
	if not b then
		return
	end
	alpha *= clamp((cf.Position - lens).Magnitude / 3 - 1, 0, 1) -- gone at 3 studs from the camera, all there at 6
	if alpha < 0.02 or scale < 0.02 then
		if b.a > 0 then
			b.a = 0
			b.p.Transparency = 1
			move(b.p, PARK)
		end
		return
	end
	if math.abs(alpha - b.a) > 0.02 then
		b.a = alpha
		b.p.Transparency = 1 - alpha
	end
	if math.abs(scale - b.s) > 0.01 * scale then
		b.s = scale
		b.p.Size = b.size * scale
	end
	move(b.p, cf * CF(b.pv * -scale))
end

-- a ribbon that a moving pair of points leaves behind; flat = it lies like a road, else it stands like a curtain
local function trail(o)
	local p = part(V3(0.2, 0.2, 0.2))
	local a, b = Instance.new("Attachment"), Instance.new("Attachment")
	a.Parent, b.Parent = p, p
	local t = Instance.new("Trail")
	t.Attachment0, t.Attachment1 = a, b
	t.Texture, t.TextureLength, t.TextureMode = tex(o.tex), o.len or 4, if o.whole then Enum.TextureMode.Stretch else Enum.TextureMode.Wrap
	t.Color = o.color or ColorSequence.new(WHITE)
	t.Transparency = seqT(o.alpha or { 0, 0, 0.5, 0.25, 1, 1 })
	t.Lifetime, t.LightEmission, t.LightInfluence, t.FaceCamera, t.MinLength = o.life, o.light or 1, 0, o.face == true, 0.12
	if o.taper then
		t.WidthScale = seqT(o.taper)
	end
	t.Enabled = false
	t.Parent = p
	return { p = p, a = a, b = b, t = t, w = 0, flat = o.flat, on = false, life = o.life }
end
local function draw(r, cf, width, on, sp, len) -- sp, len: at `sp` studs a second it stays `len` studs long, so it never reaches the camera
	if on ~= r.on then
		r.on = on
		if on then
			r.t:Clear()
		end
		r.t.Enabled = on
	end
	if not on then
		return
	end
	if len then
		local life = clamp(len / max(sp, 1), 0.07, r.life)
		if math.abs(life - (r.now or 0)) > 0.12 * life then
			r.now = life
			r.t.Lifetime = life
		end
	end
	if math.abs(width - r.w) > 0.04 then
		r.w = width
		local side = if r.flat then V3(width / 2, 0, 0) else V3(0, width / 2, 0)
		r.a.Position, r.b.Position = side, -side
	end
	move(r.p, cf)
end

-- beams with two free ends, pooled by look
local function beam(o)
	local a, b = Instance.new("Attachment"), Instance.new("Attachment")
	if not thrower then
		thrower = part()
		thrower.CFrame = CFrame.identity
	end
	a.Parent, b.Parent = thrower, thrower
	local q = Instance.new("Beam")
	q.Attachment0, q.Attachment1 = a, b
	q.Texture, q.TextureMode, q.TextureLength, q.TextureSpeed = tex(o.tex), if o.len then Enum.TextureMode.Wrap else Enum.TextureMode.Stretch, o.len or 1, o.speed or 0
	q.Color, q.LightEmission, q.LightInfluence, q.Brightness = o.color or ColorSequence.new(WHITE), o.light or 1, 0, o.bright or 1
	q.FaceCamera, q.Segments, q.ZOffset = o.face ~= false, o.seg or 1, o.zoff or 0
	q.Enabled = false
	q.Parent = thrower
	return { q = q, a = a, b = b, al = -1, on = false }
end
local pools = {}
local MAKE = {
	bolt = function()
		return beam({ tex = "aura_bolt", len = 6, seg = 8, light = 0.2 })
	end,
	curtain = function()
		return beam({ tex = "aura_aurora", len = 9, seg = 7, face = false, speed = 0.05, light = 0.15 })
	end,
	ray = function()
		return beam({ tex = "aura_ray", light = 0.35 })
	end,
	vane = function() -- the light an Ascended pet draws behind its shoulders
		return trail({ tex = "aura_ribbon", color = cs(WHITE, rgb(150, 196, 255), rgb(196, 176, 255)), life = 0.9, face = true, len = 6, light = 0.1, alpha = { 0, 0.05, 0.5, 0.35, 1, 1 }, taper = { 0, 1, 1, 0.1 } })
	end,
	hue = function() -- a ray that keeps its colour before the bright sky
		return beam({ tex = "aura_ray", seg = 5, light = 0.05 })
	end,
	flyer = function() -- the head of a gust and what it draws behind it
		return trail({ tex = "aura_ribbon", len = 7, life = 0.8, face = true, alpha = { 0, 0.05, 0.5, 0.45, 1, 1 }, taper = { 0, 1, 1, 0.15 } })
	end,
	tail = function()
		return trail({ tex = "aura_ribbon", color = cs(rgb(240, 140, 255), rgb(140, 70, 255), rgb(62, 60, 236)), life = 0.8, face = true, len = 5, light = 0.05, alpha = { 0, 0.1, 0.5, 0.35, 1, 1 }, taper = { 0, 1, 1, 0.1 } })
	end,
	rut = function()
		return trail({ tex = "aura_track", life = 1.5, flat = true, len = 3.4, light = 0, alpha = { 0, 0, 0.45, 0.15, 1, 1 }, taper = { 0, 1, 0.6, 0.9, 1, 0.45 } })
	end,
	blaze = function() -- the same track in the air: fire
		return trail({ tex = "aura_ribbon", color = cs(rgb(255, 244, 170), rgb(255, 150, 20), rgb(240, 50, 20)), life = 1.5, face = true, len = 7, light = 0.25, alpha = { 0, 0, 0.45, 0.15, 1, 1 }, taper = { 0, 1, 1, 0.3 } })
	end,
}
local function take(kind) -- one of MAKE, or a solid piece by its name
	local row = pools[kind]
	return row and table.remove(row) or (if MAKE[kind] then MAKE[kind]() else bit(kind))
end
local function give(kind, x)
	if x then
		pools[kind] = pools[kind] or {}
		table.insert(pools[kind], x)
	end
end
local function shine(b, p0, p1, w0, w1, a0, a1, knee, peak) -- a beam from p0 to p1; a0, a1 = how solid it is at each end, peak = and at `knee` of its way (a joint of the beam has to lie there: the engine asks only at the joints)
	local on = a0 > 0.02 or a1 > 0.02 or (peak or 0) > 0.02
	if on ~= b.on then
		b.on = on
		b.q.Enabled = on
	end
	if not on then
		return
	end
	b.a.WorldPosition, b.b.WorldPosition = p0, p1
	b.q.Width0, b.q.Width1 = w0, w1
	local key = (floor((peak or 0) * 40) * 100 + floor(a0 * 40)) * 100 + floor(a1 * 40)
	if key ~= b.al then
		b.al = key
		b.q.Transparency = if peak then NumberSequence.new({ NumberSequenceKeypoint.new(0, 1 - a0), NumberSequenceKeypoint.new(knee, 1 - peak), NumberSequenceKeypoint.new(1, 1 - a1) }) else NumberSequence.new(1 - a0, 1 - a1)
	end
end

-- what comes up out of the grass where a pet has walked ---------------------------------------------------------------
-- Solid pieces that rise from under the lawn and go back into it. They are only moved, so a hundred of them are one call.
-- s = size, life, up and down = the seconds it takes to come and to go, high = how far its foot leaves the ground (0: it
-- stands there), lean; spin and tumble = radians a second; tick = it turns in jerks, like the works of a clock; slips = it jumps aside and is gone
-- for moments, like the pet it belongs to

local TILE, STONE = { s = 1.4, life = 1.6, up = 0.62, down = 0.7, high = 1.2, lean = 0.3, spin = 2.6, tumble = 3.4 }, { s = 1.05, life = 2.2, up = 0.9, down = 0.26, high = 0.9, lean = 0.1, spin = 0.9, tumble = 0.5 }
local BLOOM, COG = { s = 1.05, life = 3.6, up = 0.5, down = 0.7, high = 0, lean = 0.22, sway = 0.06 }, { s = 1, life = 3.2, up = 0.45, down = 0.55, high = 0.12, lean = 0.2, tick = true }
local SPLINT, SLIVER = { s = 1.3, life = 2.8, up = 0.13, down = 0.5, high = 0, lean = 0.2 }, { s = 1.1, life = 1.2, up = 0.08, down = 0.1, high = 0, lean = 0.34, slips = true }
local COAL = { s = 1.15, life = 2.6, up = 0.16, down = 0.9, high = 0, lean = 0.2 }
local CROPS = { TileA = TILE, TileB = TILE, TileC = TILE, StoneA = STONE, StoneB = STONE, StoneC = STONE, BloomA = BLOOM, BloomB = BLOOM, CogA = COG, CogB = COG,
	SplintA = SPLINT, SplintB = SPLINT, SplintC = SPLINT, SliverA = SLIVER, SliverB = SLIVER, CoalA = COAL, CoalB = COAL }
local CROP = if TOUCH then 24 else 90
local crop = {}
local function sprout(kind, at, k) -- kind = the name of a piece, or several to choose from
	kind = if type(kind) == "table" then kind[rng:NextInteger(1, #kind)] else kind
	local b = #crop < CROP and take(kind)
	if not b then
		return
	end
	local c = CROPS[kind]
	k = min(k, 2) * c.s * rng:NextNumber(0.75, 1.15)
	b.s, b.p.Size = k, b.size * k
	if b.a < 1 then
		b.a, b.p.Transparency = 1, 0
	end
	table.insert(crop, { b = b, kind = kind, c = c, k = k, t = 0, high = c.high * k * rng:NextNumber(0.6, 1.6), life = c.life * rng:NextNumber(0.85, 1.2), way = if rng:NextNumber() < 0.5 then -1 else 1,
		deep = 0.1 + k * (if c.tumble then b.size.Magnitude / 2 else b.size.Y / 2 - b.pv.Y),
		root = CF(at) * ANG(0, rng:NextNumber() * TAU, 0) * ANG(c.lean * rng:NextNumber(-1, 1), 0, c.lean * rng:NextNumber(-1, 1)) })
end
local function stepCrop(dt, now)
	for i = #crop, 1, -1 do
		local x = crop[i]
		x.t += dt
		local b, c, left = x.b, x.c, x.life - x.t
		if left <= 0 then
			move(b.p, PARK)
			give(x.kind, b)
			crop[i] = crop[#crop]
			crop[#crop] = nil
		else
			local u, v = min(1, x.t / c.up), max(0, 1 - left / c.down)
			local cf = x.root * CF(0, -x.deep + (x.deep + x.high) * out(u) * (1 + 0.55 * u * (1 - u)) * (1 - v * v), 0)
			if c.tumble then
				cf *= ANG(c.tumble * x.t, c.spin * x.t * x.way, 0)
			elseif c.tick then
				local n = x.t * 1.7
				cf *= ANG(0, 0, (floor(n) + min(1, n % 1 * 6)) * 0.63 * x.way)
			elseif c.sway then
				cf *= ANG(c.sway * sin(now * 1.9 + x.life * 9), 0, 0)
			elseif c.slips then
				local q = (sin(floor(now * 13) * 12.9898 + x.life * 78.2) * 43758.5453) % 1
				cf = if q > 0.88 then PARK elseif q > 0.6 then cf * CF((q - 0.74) * 2.2 * x.k, 0, 0) else cf
			end
			move(b.p, cf * CF(b.pv * -x.k))
		end
	end
end

-- short things that run for a while ----------------------------------------------------------------------------------

local acts = {}
local function act(a, life, step, done)
	table.insert(acts, { a = a, t = 0, life = life, step = step, done = done })
end

-- a pen pet leaves nothing outside its own fence: the nearest place to `at` that is `r` clear of it
local INSIDE = WorldConfig.PLOT_SIZE.X / 2 - 1.4
local function keep(a, at, r)
	if not a.yard then
		return at
	end
	local p, e = a.yard:PointToObjectSpace(at), INSIDE - (r or 0.8)
	return a.yard * V3(clamp(p.X, -e, e), p.Y, clamp(p.Z, -e, e))
end
-- where it has just walked: behind its hind feet (far = -1: before its front ones), never further out than its own sides
local function behind(a, far)
	local ground = CF(a.pos.X, a.gy or a.pos.Y, a.pos.Z)
	if a.by and a.sp > 3 then -- beside a player it runs, and the camera with it: what grows in its steps starts ahead of it, so that it stands when the pet treads there
		return (ground * ANG(0, a.yaw, 0) * CF(rng:NextNumber(-0.75, 0.75) * a.w, 0, -min(0.3 * a.sp, 10))).Position
	end
	return keep(a, (ground * ANG(0, a.turn, 0) * CF(rng:NextNumber(-0.75, 0.75) * a.w, 0, (far or 1) * a.bl * rng:NextNumber(0.95, 1.3))).Position)
end
-- a place on its way round the pet, `m` * k off its sides (a long pet's flanks are nearer than its nose), at `y` of its height
local function orbit(a, g, m, y)
	m *= a.k * a.near
	local x, z = sin(g - a.yaw) / (a.wide + m), cos(g - a.yaw) / (a.l + m)
	local R = 1 / math.sqrt(x * x + z * z)
	local mid = a.cf * V3(0, 0.5 * a.h, 0) -- in a flight it leans far forward: its body is not above its feet then
	local at = V3(mid.X + sin(g) * R, mid.Y + (y - 0.5) * a.h, mid.Z + cos(g) * R)
	if a.by then -- on its player's side it passes over the pet, not across the player's back
		local s = max(0, (at - a.cf.Position):Dot(a.mate))
		at += V3(0, 0.25 * s, 0) - a.mate * (0.6 * s)
	end
	return at
end
-- fn(at) for each of its last steps, one after another over `secs`: away from the pet, or (home) toward it
local function along(a, secs, home, fn, done)
	local list, n = {}, 0
	for i = #a.steps, 1, -1 do
		if (a.steps[i] - a.pos).Magnitude > 0.9 * a.r and not (a.by and (a.steps[i] - lens).Magnitude < 9.5) then -- what is still under it stays there, and what lies before the camera
			table.insert(list, if home then 1 else #list + 1, a.steps[i])
		end
	end
	act(a, secs, function(u)
		while n < #list and n <= u * #list do
			n += 1
			if a.gy then
				fn(list[n])
			end
		end
	end, done)
end

local state = nil -- ClientState, for the sounds
local function sfx(a, key, vol)
	if state and state.PlaySfx then
		state.PlaySfx(key, { Volume = vol, At = a.root })
	end
end

-- copies of the pet, faint. Eternal's after-images keep the pet's own colours, so its stripes, eyes and legs are seen: in one
-- colour a round shell is only a disc. Secret's echoes are shapes of light in `col`
local function copy(a, col)
	local c = a.model:Clone()
	for _, x in c:GetDescendants() do
		if x:IsA("BasePart") then
			x.CastShadow, x.Anchored, x.LocalTransparencyModifier = false, true, 0
			x.CanCollide, x.CanQuery, x.CanTouch = false, false, false
			x.Material = Enum.Material.SmoothPlastic
			x.Transparency = if x.Transparency > 0.98 then 1 else 0.97
			if col then
				x.Color = col
				if x:IsA("MeshPart") then
					x.TextureID = ""
				end
			end
		elseif not (x:IsA("SpecialMesh") or x:IsA("Model") or x:IsA("Folder")) then
			x:Destroy()
		end
	end
	local list = {}
	for _, x in c:GetDescendants() do
		if x:IsA("BasePart") then
			table.insert(list, x)
		end
	end
	c.Name = "TierEcho"
	c.Parent = host()
	return { model = c, parts = list, al = 0 }
end
local function sources(a)
	if not a.src then
		a.src = {}
		for _, x in a.model:GetDescendants() do
			if x:IsA("BasePart") then
				table.insert(a.src, x)
			end
		end
	end
	return a.src
end
local function thin(e, a, alpha)
	if math.abs(alpha - e.al) < 0.02 then
		return
	end
	e.al = alpha
	for i, p in e.parts do
		local s = a.src[i]
		p.Transparency = if s and s.Transparency > 0.98 then 1 else 1 - 0.55 * alpha
	end
	if alpha <= 0.02 then
		for _, p in e.parts do
			move(p, PARK)
		end
	end
end

-- the tiers ----------------------------------------------------------------------------------------------------------
-- a: model, root, cf (the pet's own frame at its feet), pos, yaw, gy (the ground, nil in the air), up (how far over it), k
-- (1 = a pet 5 studs long), r (half its longer side), l and wide (half its length, half its width), w (the smaller of the two), h (its
-- height), sp (studs a second), rest (0 .. 1, standing still), see (0 .. 1, how much of the aura shows), steps (where it last trod), it
-- (this pet's own things), pen and yard (its pen's number and place; nil for a pet that goes with a player), packed (above)
-- by (it goes on foot beside a player and the camera is right behind it), mate (the way to that player), low (on foot or in a pen: things stay small and close), near (0.6 = by,
-- else 1: how far off and how large what circles it is), back, turn and bl (the frame, its yaw and the pet's half length for what stands
-- behind it: its own; by a player's side it points away from the camera, so such things are seen past the pet and not before it),
-- run, rl and rw (the same for what runs past it: along its walk; by a player's side from the left to the right of the picture)
-- make(a); each(a, dt, now, full) every frame it moves; foot(a, at) a step; land(a, at, power) after a hop; fly(a, cf, dt)
-- while it is in the air; show(a) its flourish

local function spot(a, x, y, z) -- a point of the pet, in shares of its half length and height
	return a.cf * V3(x * a.r, y * a.h, z * a.r)
end
local function every(a, key, gap, dt) -- true once every `gap` seconds
	local t = (a[key] or rng:NextNumber() * gap) + dt
	a[key] = if t >= gap then 0 else t
	return t >= gap
end
-- something flies past the pet and draws a ribbon; o.path(u) is a point in the frame `run`, or in `back` for what falls behind it
local function gust(a, o)
	local r = take("flyer")
	r.t.Color, r.t.LightEmission, r.life, r.now = o.color, o.light or 1, o.life, 0
	act(a, o.secs, function(u, dt)
		local at = (if o.falls then a.back else a.run) * o.path(u)
		draw(r, CF(at), o.width * a.k, u < 0.94, if a.gy then 1 else a.sp, 9 * a.k)
		if o.each then
			o.each(at, u, dt)
		end
	end, function()
		draw(r, PARK, 0, false)
		give("flyer", r)
		if o.done and not a.dead then
			o.done()
		end
	end)
end

-- a bolt from p0 to p1 that flickers three times
local function bolt(a, p0, p1, width, life)
	local b = take("bolt")
	local seen, from = -1, if a.low then nil else a.pos -- a pet that flies takes its lightning along
	act(a, life or 0.26, function(u)
		local n = floor(u * 5)
		local on = n % 2 == 0
		if n ~= seen then
			seen = n
			b.q.CurveSize0, b.q.CurveSize1 = rng:NextNumber(-0.7, 0.7) * a.k, rng:NextNumber(-0.7, 0.7) * a.k
			b.a.CFrame, b.b.CFrame = ANG(0, rng:NextNumber() * TAU, 0.6), ANG(0, rng:NextNumber() * TAU, -0.6)
			b.q.TextureSpeed = rng:NextNumber(-6, 6)
		end
		local d = if from then a.pos - from else Vector3.zero
		shine(b, p0 + d, p1 + d, width, width * 0.7, if on then a.see else 0, if on then a.see else 0)
	end, function()
		shine(b, p0, p1, 0, 0, 0, 0)
		give("bolt", b)
	end)
end

-- a crown of water with its foot on `at` (the foot is 0.22 of the picture under its middle; `emit` rounds sizes to halves)
local function splash(k, at)
	emit("splash", k, CF(at + V3(0, 0.5 * clamp(floor(k * 2 + 0.5), 1, 6), 0)), 1)
end

local SUN = V3(0.34, 0.90, -0.26).Unit
local RAINBOW = { rgb(255, 84, 84), rgb(255, 170, 60), rgb(255, 240, 90), rgb(110, 240, 120), rgb(90, 214, 255), rgb(130, 130, 255), rgb(246, 110, 255) }

local TIER = {}

TIER.Common = {
	foot = function(a, at)
		if a.sp > 3.5 * a.k then
			emit("puff", min(a.k, if a.by then 1.3 else 3) * 0.5, CF(at) * ANG(0, a.yaw, 0) * ANG(0.9, 0, 0), 1) -- beside a player no larger than before the sizes of 2026-12-23
		end
	end,
	land = function(a, at, power)
		scatter("puff", a.k * (0.55 + 0.4 * power), at, 6, a.r * 0.6, 1.2)
	end,
	fly = function(a, cf, dt)
		if every(a, "t1", 0.2, dt) then
			wake(a, "cloud", a.k * 1.1, rng:NextNumber(-0.4, 0.4), 0.15, 1, 1)
		end
	end,
	show = function(a) -- the breeze comes up its walk, curls once behind its back, runs on along its side and takes a feather along
		local side = if rng:NextNumber() < 0.5 then -1 else 1
		local R = 0.32 * a.h
		gust(a, { secs = 1.6, width = 0.7, color = cs(rgb(206, 232, 255), rgb(84, 146, 236)), light = 0.1, life = 0.75, path = function(u)
			local g = clamp((u - 0.08) / 0.34, 0, 1) * TAU
			return V3(side * (a.rw * ease(u) + 0.5 * a.k), 0.26 * a.h + R * (1 - cos(g)), a.rl + (3.6 - 8.2 * u) * a.k - R * 1.6 * sin(g))
		end, each = function(at, u, dt)
			if u > 0.25 and every(a, "t2", 0.4, dt) then
				emit("feather", a.k * 0.8, CF(at), 1)
			end
		end })
	end,
}

TIER.Uncommon = {
	foot = function(a, at)
		if rng:NextNumber() < 0.55 then
			emit("leaf", a.k * 0.8, CF(at) * ANG(0, a.yaw + rng:NextNumber(-0.8, 0.8), 0) * ANG(0.5, 0, 0), 1)
		end
	end,
	land = function(a, at, power)
		scatter("leaf", a.k * (0.8 + 0.35 * power), at, 6, a.r * 0.6, 0.8)
		scatter("gold", a.k * (0.7 + 0.3 * power), at, 5, a.r * 0.5, 0.6) -- the turned ones stand out on the lawn
	end,
	fly = function(a, cf, dt)
		if every(a, "t1", 0.11, dt) then
			wake(a, if rng:NextNumber() < 0.65 then "leaf" else "gold", a.k * 1.25, rng:NextNumber(-0.7, 0.7), rng:NextNumber(0.1, 0.8), 0.9, 1)
		end
	end,
	show = function(a) -- the leaf wind blows through: a gust from behind it carries leaves past both its sides
		for side = -1, 1, 2 do
			gust(a, { secs = 1.15, width = 0.55, color = cs(rgb(214, 255, 190), rgb(74, 176, 60)), light = 0.05, life = 0.6, path = function(u)
				return V3(side * (a.rw + (0.5 + 0.3 * sin(u * 7 + side)) * a.k), (0.3 + 0.14 * sin(u * 9 + side)) * a.h, a.rl + (2.6 - 7 * u) * a.k)
			end, each = function(at, u, dt)
				if u < 0.8 and every(a, "t2", 0.06, dt) then -- both gusts count on one clock
					emit(if rng:NextNumber() < 0.6 then "leaf" else "gold", a.k, CF(at + V3(rng:NextNumber(-0.5, 0.5) * a.k, rng:NextNumber(-0.25, 0.25) * a.h, rng:NextNumber(-0.5, 0.5) * a.k)) * a.run.Rotation * ANG(-1.15, 0, 0), 1)
				end
			end })
		end
	end,
}

TIER.Rare = {
	foot = function(a, at)
		emit("puddle", a.k, CF(at + V3(0, 0.06, 0)), 1)
		splash(a.k * 0.9, at)
	end,
	land = function(a, at, power)
		local s = a.k * (0.9 + 0.5 * power)
		splash(s * 1.5, at)
		emit("puddle", s * 1.4, CF(at + V3(0, 0.06, 0)), 1)
		scatter("drop", a.k, at, 8, a.r * 0.5, 0.6)
	end,
	each = function(a, dt, now, full)
		if full and a.gy and a.rest > 0.8 and every(a, "t1", 2.2, dt) then -- it stands dripping
			local at = behind(a, if rng:NextNumber() < 0.5 then 1 else -1)
			emit("puddle", a.k * 0.7, CF(at + V3(0, 0.06, 0)), 1)
			splash(a.k * 0.6, at)
		end
	end,
	fly = function(a, cf, dt) -- it runs on water that is not there
		if every(a, "t1", 0.17, dt) then
			a.side = -a.side
			wake(a, "splash", a.k * 0.8, a.side * 0.4, 0.05, 0, 1)
			wake(a, "drop", a.k * 1.2, a.side * 0.4, 0, 0.2, 2)
		end
	end,
	show = function(a) -- a wave comes running up its walk and breaks under it
		along(a, 0.75, true, function(at)
			splash(a.k * 1.3, at)
			emit("puddle", a.k, CF(at + V3(0, 0.06, 0)), 1)
			emit("drop", a.k, CF(at), 3)
		end, function()
			if a.gy and not a.dead then
				splash(a.k * 2.4, V3(a.pos.X, a.gy + 0.05, a.pos.Z))
				scatter("drop", a.k * 1.3, V3(a.pos.X, a.gy + 0.2, a.pos.Z), 10, a.r * 0.6, 0.5)
			end
		end)
	end,
}

TIER.Epic = {
	make = function(a)
		a.it.wind = { take("flyer"), take("flyer") }
		for _, r in a.it.wind do
			r.t.Color, r.t.LightEmission = cs(rgb(186, 126, 255), rgb(92, 20, 214)), 0.05
		end
	end,
	each = function(a, dt, now, full)
		-- in the air a little cyclone runs round it
		for i, r in a.it.wind do
			local g = -now * 8.5 + a.seed + i * math.pi
			local R = a.r + (0.35 + 0.2 * sin(now * 2.3 + i)) * a.k
			draw(r, CF(a.cf.X + sin(g) * R, a.cf.Y + (0.10 + 0.10 * i + 0.06 * sin(now * 3 + i * 2)) * a.h, a.cf.Z + cos(g) * R), 0.62 * a.k, full and a.gy == nil and a.see > 0.4, a.sp, 12 * a.k)
		end
		if not full then
			return
		end
		a.zap = (a.zap or rng:NextNumber()) - dt * (if a.sp > 2 then 1.5 else 1)
		if a.zap <= 0 then
			a.zap = rng:NextNumber(0.2, 0.75)
			local sx, sz = if rng:NextNumber() < 0.5 then -1 else 1, if rng:NextNumber() < 0.6 then -1 else 1
			local foot, ear = spot(a, 0.55 * sx, 0.04, 0.70 * sz), spot(a, 0.36 * (if rng:NextNumber() < 0.5 then sx else -sx), 1.0, -0.45)
			bolt(a, foot, ear, 2.4 * a.k)
			emit("spark", a.k, CF(foot), 1)
			emit("spark", a.k * 0.8, CF(ear), 1)
			if rng:NextNumber() < 0.6 then
				local f2 = spot(a, -0.55 * sx, 0.04, 0.70 * sz)
				bolt(a, foot, f2, 2 * a.k)
				emit("spark", a.k * 0.7, CF(f2), 1)
			end
		end
	end,
	land = function(a, at)
		for i = 1, 4 do -- the charge leaves it through its feet, up its sides
			bolt(a, at + V3(0, 0.1, 0), spot(a, if i % 2 == 0 then 0.6 else -0.6, 0.55, if i < 3 then 0.8 else -0.8), 2 * a.k, 0.22)
		end
	end,
	fly = function(a, cf, dt) -- small whirlwinds chase it
		if every(a, "t2", 0.42, dt) then
			a.side = -a.side
			wake(a, "funnel", a.k * 0.42, a.side * 0.9, 0.3, 0.8, 1)
		end
	end,
	show = function(a) -- a whirlwind as high as the pet stands up on its walk behind it, and a bolt comes down into it
		if not a.low then -- in a flight there is no ground for it to stand on: the charge runs over the whole pet
			for i = 1, 4 do
				local x, z = if i % 2 == 0 then 0.8 else -0.8, if i < 3 then 0.7 else -0.7
				bolt(a, spot(a, x, 0.05, z), spot(a, -0.5 * x, 1.05, -z), 3 * a.k, 0.55)
			end
			return
		end
		local size = clamp(floor(2 * a.h / 11.9 + 0.3), 1, 6) / 2 -- in the halves `emit` has: grown it is 11.9 high and stands on the ground, before and after it hangs over it
		local at = spot(a, 0, 0, 0)
		at = keep(a, V3(at.X, a.gy or a.cf.Y, at.Z) + ANG(0, a.turn, 0) * (if a.by then V3(-a.rl - 2.6 * size, 0, size) else V3(0, 0, a.bl + 3.6 * size)), 4.9 * size) -- beside a player on its free side: behind it are his wings
		emit("funnel", size, CF(at + V3(0, 5.6 * size, 0)), 1)
		task.delay(0.95, function()
			if a.see > 0.3 then
				bolt(a, at + V3(1.5, 17 * a.k, -1), at, 5 * a.k, 0.34)
				emit("spark", a.k * 2, CF(at + V3(0, 0.4, 0)), 2)
				scatter("puff", a.k * 0.8, at, 4, 0.5, 1.2)
			end
		end)
	end,
}

TIER.Legendary = {
	make = function(a)
		a.it.wide = beam({ tex = "aura_shaft", seg = 10, light = 0.4, speed = 0.05, zoff = -1.2 * a.r - 2.5 * a.k }) -- painted: added light is gone on the bright lawn; it stands behind the pet and its name
		a.it.at = a.pos
	end,
	each = function(a, dt, now, full)
		local it = a.it
		local how = if not a.low then "air" elseif a.by then "by" else "pen"
		if it.how ~= how then -- in the pens the light stands behind the pet and its name; so near the camera that would be behind the lawn
			it.how = how
			it.wide.q.ZOffset = if how == "by" then 0.3 * a.r else -1.2 * a.r - 2.5 * a.k
			it.wide.q.LightEmission = if how == "air" then 0 else 0.4 -- what a flight passes is so bright that added light is lost before it
		end
		it.at = if a.low then it.at:Lerp(a.pos, 1 - math.exp(-dt * (if a.by then 14 else 3.2))) else a.cf * V3(0, 0.2 * a.h, 0) -- the sun follows it, a little late, but never as late as the camera: in a flight it keeps up
		local g = if a.gy then V3(it.at.X, a.gy + 0.3 * a.h, it.at.Z) else it.at -- it falls on the pet, not on the lawn
		local s = (a.see * (0.86 + 0.14 * sin(now * 1.3 + a.seed))) * (1 + (a.flare or 0)) * (if a.packed then 0.55 else 1)
		local way = if a.by then ANG(0, a.turn, 0) * V3(-0.74, 0.67, 0) else SUN -- beside a player a low sun, from the side where his wings are not
		if a.low then
			shine(it.wide, g, g + way * (if a.by then 12 else 21) * a.k, (if a.by then 0.85 else 1.7) * a.r, (if a.by then 0.7 else 1.3) * a.r + (if a.by then 0.4 else 0.8), 0, 0, 0.1, min((if a.by then 0.62 else 0.7) * s, 1))
		else -- slim and out to the side, for the prints rise straight up and the rings and rocks ahead have to be seen past it
			shine(it.wide, g, g + V3(6.7, 10, 0) * a.k, 1.25 * a.r, 1.8 * a.r, 0.5 * a.see, 0, 0.5, min(1.1 * s, 1))
		end
		if full and every(a, "t1", 0.26, dt) then
			local y = rng:NextNumber(0.1, 0.95) * a.h
			emit("dust", a.k, CF(g + way * y + V3(rng:NextNumber(-0.8, 0.8) * a.r, 0, rng:NextNumber(-0.8, 0.8) * a.r)), 1)
		end
	end,
	foot = function(a, at)
		emit("paw", a.k, CF(at + V3(0, 0.09, 0)) * ANG(0, a.yaw, 0), 1)
	end,
	land = function(a, at)
		scatter("dust", a.k * 1.3, at, 8, a.r * 0.6, 0.9)
	end,
	fly = function(a, cf, dt) -- its gold prints hang in the air
		if every(a, "t2", 0.13, dt) then
			a.side = -a.side
			wake(a, "paw", a.k * 0.8, a.side * 0.42, -0.04, 0.2, 1)
		end
	end,
	show = function(a) -- what Midas touched: for a breath it is gilded, and its last prints rise out of the grass
		local g = Instance.new("Highlight")
		g.FillColor, g.OutlineColor, g.DepthMode = rgb(255, 178, 20), rgb(255, 240, 170), Enum.HighlightDepthMode.Occluded
		g.FillTransparency, g.OutlineTransparency = 1, 1
		g.Adornee, g.Parent = a.model, host()
		act(a, 2.1, function(u)
			local q = hump(u, 0.2, 0.55)
			a.flare = 0.7 * q
			g.FillTransparency, g.OutlineTransparency = 1 - 0.3 * q * a.see, 1 - 0.8 * q * a.see
		end, function()
			a.flare = 0
			g:Destroy()
		end)
		along(a, 1.2, false, function(at)
			emit("paw", a.k, CF(at + V3(0, 0.1, 0)) * ANG(0, a.yaw, 0), 1)
			emit("lift", a.k, CF(at + V3(0, 0.2, 0)), 1)
			emit("dust", a.k * 1.2, CF(at), 2)
		end)
	end,
}

-- a wing on a board. The picture grows from its left edge, a fifth up from its foot: that corner stands at `at`, between the
-- shoulders, the wing sweeps out, up and a little back; roll = its beat about the spine, lean = back from upright. Turned half
-- round for the left side, a board has its right edge outward again and its foot down
local function board(q, at, g, side, roll, lean, s, root, alpha)
	local cf = CF(at) * ANG(0, g, 0) * ANG(0, -0.42 * side, 0) * ANG(0, 0, side * roll) * ANG(math.pi / 2 + lean, 0, 0)
	if side < 0 then
		cf *= ANG(0, 0, math.pi)
	end
	lay(q, cf * CF(root * s, 0, -0.30 * s), s, alpha)
end
local function lick(a, at, k) -- a flame standing on the ground: half of it is 1.17 high for every whole step of size
	k = clamp(floor(k * a.k * 2 + 0.5), 1, 6) / 2
	emit("flame", k, CF(at + V3(0, 1.15 * k, 0)), 1)
end
TIER.Mythic = {
	make = function(a)
		a.it.wing = {}
		for i = 1, 2 do
			local q = quad("aura_wing_fb", true)
			for _, d in q.d do
				d.UVScale = Vector2.new(0.25, 0.25)
			end
			a.it.wing[i] = q
		end
		a.it.open = 0
	end,
	each = function(a, dt, now, full)
		local it = a.it
		local want = if a.gy == nil then 1 else a.rest
		it.open += clamp(want - it.open, -dt * 2.6, dt * 1.7)
		local o = out(it.open)
		local f = floor(now * 15 + a.seed) % 8
		if f ~= it.f then
			it.f = f
			for _, q in it.wing do
				for i, d in q.d do -- the far face shows the mirrored half of the sheet, so both faces are one wing
					d.UVOffset = Vector2.new(f % 4 * 0.25, (floor(f / 4) + 2 * (i - 1)) * 0.25)
				end
			end
		end
		local beat = (a.beat or 0) * (if a.low then 0.6 else 1)
		-- on the ground they are smaller and spread out flat from the back of its back, like a gliding bird's, so its name stands free
		-- over them, they draw back for a beat only a little, and they lean back, so from above there is a wing and not a line
		local flap = (if a.low then 0.16 else 0.30) * sin(now * (if a.gy then 2.1 else 7) + a.seed) - (if a.low and beat < 0 then 0.3 else 1) * beat - (if a.by then 0.45 elseif a.low then 0.82 else 0)
		local s = (1.7 * a.r + 0.9 * a.k) * (if a.by then 0.48 elseif a.packed then 0.58 elseif a.pen then 0.72 else 1) * (0.35 + 0.65 * o) * (1 + 0.30 * math.abs(beat))
		for i, q in it.wing do
			local side = if i == 1 then 1 else -1
			local at, g = a.cf * V3(0.12 * side * a.r, (if a.low then 0.62 else 0.70) * a.h, if a.low then 0.35 * a.l else -0.02 * a.r), a.yaw
			if a.by then -- so close, a wing seen along its edge is only a line: this pair keeps its face to the camera
				g = a.turn + math.pi
				at = a.cf * V3(0, 0.62 * a.h, 0.2 * a.l) + ANG(0, g, 0) * V3(0.12 * side * a.r, 0, 0)
			end
			board(q, at, g, side, 0.10 + flap, if a.low then 0.6 else 0, s, 0.45, 0.96 * o * a.see)
		end
		if full and a.gy and it.open > 0.6 and every(a, "t1", 0.16, dt) then
			local side = if rng:NextNumber() < 0.5 then -1 else 1
			emit("ember", a.k, a.cf * CF(side * rng:NextNumber(0.5, 1.6) * a.r, rng:NextNumber(0.8, 1.4) * a.h, 0.4 * a.r), 1)
		end
	end,
	foot = function(a, at)
		for _ = 1, 2 do
			lick(a, at + V3(rng:NextNumber(-0.35, 0.35) * a.w, 0, rng:NextNumber(-0.35, 0.35) * a.w), 0.5)
		end
		emit("ember", a.k, CF(at + V3(0, 0.3, 0)), 2)
	end,
	land = function(a, at)
		for i = 1, 5 do
			local g = i * TAU / 5 + rng:NextNumber()
			lick(a, at + V3(sin(g), 0, cos(g)) * a.w * rng:NextNumber(0.4, 1.1), if i < 3 then 0.8 else 0.5)
		end
		scatter("ember", a.k, at, 5, a.r * 0.6, 0.6, 2)
	end,
	fly = function(a, cf, dt)
		if every(a, "t2", 0.05, dt) then
			wake(a, "flame", a.k * 0.8, rng:NextNumber(-0.4, 0.4), 0.35, 1, 1)
			wake(a, "ember", a.k, rng:NextNumber(-0.7, 0.7), 0.4, 1, 1)
		end
	end,
	show = function(a) -- one great beat of its wings, and the fire it throws runs back along its steps
		a.hold = 2.4
		local thrown = false
		act(a, 1.5, function(u)
			a.beat = if u < 0.45 then -0.55 * ease(u / 0.45) elseif u < 0.6 then -0.55 + 1.45 * ease((u - 0.45) / 0.15) else 0.9 * (1 - ease((u - 0.6) / 0.4))
			if u >= 0.56 and not thrown then
				thrown = true
				scatter("ember", a.k * 1.3, a.cf * V3(0, 0.7 * a.h, 0.3 * a.r), 9, a.r, 1.1, 2)
				along(a, 0.7, false, function(at)
					lick(a, at, 0.9)
					lick(a, at + V3(rng:NextNumber(-0.6, 0.6) * a.w, 0, rng:NextNumber(-0.6, 0.6) * a.w), 0.5)
					emit("ember", a.k, CF(at), 2)
				end)
			end
		end, function()
			a.beat = 0
		end)
	end,
}

local GLASS = { "TileA", "TileB", "TileC" }
TIER.Sacred = {
	each = function(a, dt, now, full)
		if full and every(a, "t1", 0.7, dt) then -- they come off its back and sink away behind it
			local x, y, z = rng:NextNumber(-0.8, 0.8) * a.w, rng:NextNumber(0.35, 0.8) * a.h, rng:NextNumber(0.6, 1.1) * a.bl
			if a.by then -- off its flanks, where the player sees them
				x, y, z = (if a.back.RightVector:Dot(a.mate) > 0 then -1 else 1) * rng:NextNumber(0.8, 1.3) * a.rl, y + 0.2 * a.h, 0.3 * a.bl
			end
			emit("feather", a.k, a.back * CF(x, y, z) * ANG(1.9, 0, 0), 1)
		end
	end,
	foot = function(a) -- bits of a church window hop up behind it, turn once in the light and fall back into the grass
		sprout(GLASS, behind(a), a.k)
		if rng:NextNumber() < 0.45 then
			sprout(GLASS, behind(a), a.k * 0.7)
		end
	end,
	land = function(a, at)
		for i = 1, 5 do
			sprout(GLASS, behind(a, if i % 2 == 0 then 1 else -1), a.k)
		end
		scatter("feather", a.k * 0.9, at + V3(0, 0.25 * a.h, 0), 4, a.r * 0.6, 1.3)
	end,
	fly = function(a, cf, dt)
		if every(a, "t2", 0.15, dt) then
			wake(a, "plume", a.k * 1.7, rng:NextNumber(-0.8, 0.8), rng:NextNumber(0.2, 0.9), 0.8, 1)
		end
	end,
	show = function(a) -- a bell swings behind its back three times, no higher than its head, and at each stroke the glass in the grass leaps
		local b = take("Bell")
		local rung = 0
		act(a, 3.1, function(u)
			local s = hump(u, 0.10, 0.88)
			local v = clamp((u - 0.08) / 0.8, 0, 1)
			local swing = sin(v * 3 * TAU) * 0.62 * (1 - 0.55 * v)
			local top = if a.by then a.back * V3(0, 1.32 * a.h, 0.3 * a.bl) else a.back * V3(0, (if a.pen then 0.86 else 0.96) * a.h, 1.15 * a.bl + 1.1 * a.k) -- beside a player no name stands over it, so there it hangs over its back
			put(b, CF(top) * ANG(0, a.turn, 0) * ANG(0, 0, swing), 1.5 * a.k * out(s), a.see * s)
			if v > (rung + 0.25) / 3 and rung < 3 then
				rung += 1
				for _ = 1, 4 do
					emit("glint", a.k * 0.8, CF(top + V3(rng:NextNumber(-1.2, 1.2), rng:NextNumber(-1.8, 0.2), rng:NextNumber(-1.2, 1.2)) * a.k), 1)
				end
				for i = 1, if a.gy then 4 else 0 do
					sprout(GLASS, behind(a, if i % 2 == 0 then 1 else -1), a.k * (1.15 - 0.15 * rung))
				end
				if rung == 1 then
					sfx(a, "BellToll", 0.22)
					scatter("feather", a.k, top - V3(0, 1.4 * a.k, 0), 6, 0.6 * a.k, 1.6)
				end
			end
		end, function()
			put(b, PARK, 0, 0)
			give("Bell", b)
		end)
	end,
}

TIER.Divine = {
	make = function(a)
		local s = bit("Sun")
		a.it.sun = s
		if s then
			s.p.Material, s.p.Color = Enum.Material.SmoothPlastic, rgb(255, 184, 62) -- Neon would bloom into a white ball, and a pale one is only the hole in its corona
			for i, turn in { 40, -28 } do -- two coronas that turn against each other, painted, not added
				local e = FXKit.emitter(s.p, { tex = tex("aura_sun"), life = NR(2.2), size = seq({ (if i == 1 then 1.0 else 0.82) * a.k }), alpha = fade(0, 0.25, 0.7), spin = NR(turn), locked = true, zoff = -0.4 * a.k, light = 0.1 })
				e.Rate = 1.1
				a.it[i] = e
			end
		end
		a.it.rut, a.it.blaze = { take("rut"), take("rut") }, { take("blaze"), take("blaze"), take("blaze") }
	end,
	each = function(a, dt, now, full)
		local it = a.it
		local g = now * 1.15 + a.seed + (a.swing or 0)
		local at = orbit(a, g, 0.8, 0.5 + 0.24 * sin(g + 0.8))
		put(it.sun, CF(at) * ANG(0.3, now * 0.8, 0), 0.72 * a.k * a.near * (1 + 0.5 * (a.flare or 0)), a.see)
		if it.sun and a.by ~= it.small then -- its two coronas shrink with it
			it.small = a.by
			for i = 1, 2 do
				it[i].Size = seq({ (if i == 1 then 1.0 else 0.82) * a.k * (if a.by then 0.6 else 1) })
			end
		end
		draw(it.blaze[3], CF(at), (0.62 + 0.4 * (a.flare or 0)) * a.k * a.near, full and a.see > 0.5, 1.15 * (a.r + 0.8 * a.k), 1.8 * a.k) -- a short tail of fire
		if it.sun then
			local on = if a.see < 0.35 then 0 elseif a.packed then 1 else 2
			if on ~= it.on then
				it.on = on
				it[1].Enabled, it[2].Enabled = on > 0, on > 1
			end
		end
		-- the chariot's wheels burn two tracks into the ground, or into the air
		local run = full and a.sp > 1.2 and a.see > 0.5
		for i = 1, 2 do
			local cf = CF(V3(a.pos.X, if a.gy then a.gy + 0.10 else a.cf.Y - 0.10 * a.h, a.pos.Z)) * ANG(0, a.yaw, 0) * CF((3 - 2 * i) * min(0.62 * a.r, 0.8 * a.w), 0, 0.5 * a.r)
			draw(it.rut[i], cf, 0.75 * a.k, run and a.gy ~= nil, a.sp, 7 * a.k)
			draw(it.blaze[i], cf, 0.8 * a.k, run and a.gy == nil, a.sp, 8 * a.k)
		end
		if full and every(a, "t1", 0.30, dt) and a.gy and not a.by then -- large and faint: beside a player it would only be a veil before the camera
			local q = rng:NextNumber() * TAU
			emit("haze", a.k * 0.9, CF(a.pos.X + sin(q) * a.r * 1.15, a.cf.Y + 0.3 * a.h, a.pos.Z + cos(q) * a.r * 1.15), 1)
		end
	end,
	land = function(a, at)
		scatter("haze", a.k, at + V3(0, 0.2, 0), 5, a.r * 0.8, 0.6)
	end,
	show = function(a) -- the sun's chariot passes: one burning wheel rolls up from behind it, close by its side, and is gone before its nose
		local w, r = take("Wheel"), take("blaze")
		local R = min(1.2 * a.k, 0.38 * a.h) -- the wheel's own half height
		local side = if a.by or a.yard and a.cf:PointToObjectSpace(a.yard.Position).X < 0 then -1 else 1 -- where the pen has more room; beside a player beyond the pet
		act(a, 1.9, function(u)
			local e = ease(u)
			local way, s = a.rl + 1.5 * a.k, R * hump(u, 0.14, 0.86)
			local turn = ANG(0, if a.by then a.turn + math.pi / 2 else a.yaw, 0) -- the way of `run`, level
			local at = keep(a, (CF(a.pos.X, (a.gy or a.cf.Y) + s, a.pos.Z) * turn * CF(side * (a.rw + 0.5 * a.k + 0.3 * R), 0, way * (1 - 2 * e))).Position, 0.5 * R)
			put(w, CF(at) * turn * ANG(0, math.pi / 2, 0) * ANG(0, 0, -2 * way * e / R), s, a.see)
			draw(r, CF(at - V3(0, 0.55 * s, 0)), 0.9 * R, u > 0.05 and u < 0.95, if a.gy then 1 else a.sp, 8 * a.k)
			a.flare = hump(u, 0.2, 0.7)
		end, function()
			a.flare = 0
			put(w, PARK, 0, 0)
			draw(r, PARK, 0, false)
			give("Wheel", w)
			give("blaze", r)
		end)
	end,
}

TIER.Celestial = {
	make = function(a)
		a.it.moons = { bit("Moon"), bit("Crescent"), bit("Moon") }
	end,
	each = function(a, dt, now, full)
		local it = a.it
		local fl = a.flare or 0
		for i, m in it.moons do
			local w, R, s = 0.85, 0.9, 0.82
			if i == 2 then
				w, R, s = -0.55, 1.4, 0.95
			elseif i == 3 then
				w, R, s = 1.5, 0.6, 0.42
			end
			local g = now * w * (1 + fl) + a.seed + i * 2.1
			put(m, CF(orbit(a, g, R, 0.5 + 0.28 * sin(g + i))) * ANG(0.2, g + now * 0.3, 0.3), s * a.k * a.near, a.see)
		end
		-- in the air, and for its flourish, northern light stands out on both sides of it, two curtains deep, and waves
		it.sails = clamp((it.sails or 0) + (if full and (a.unfold or a.gy == nil and a.sp > 3) then dt else -dt) * 1.6, 0, 1)
		if it.sails > 0 and not it.sail then
			it.sail = { take("curtain"), take("curtain"), take("curtain"), take("curtain") }
		end
		for i, b in it.sail or {} do
			local side = if i % 2 == 0 then 1 else -1
			local s, w = it.sails * a.see * (if a.by and side * a.back.RightVector:Dot(a.mate) > 0.3 then 0 elseif i > 2 then 0.55 else 0.9), sin(now * 1.7 + i * 1.9) -- none on the side of its player: it would hang over his back
			local low = if a.low then 0.68 else 1 -- on the ground it hangs no higher than the pet's own head
			local root = a.back * CF(side * 0.7 * a.r, 0.62 * low * a.h, 0.3 * a.r) * ANG(0, 0.9 * sin(now * 1.9 + i), 0)
			local tip = a.back * CF(side * (2.5 + 0.3 * w) * a.r * (if a.low then 0.8 else 1), (0.86 + 0.16 * sin(now * 2.3 + i)) * low * a.h, (0.7 + 0.5 * w) * a.r) * ANG(0, 0.9 * sin(now * 2.2 + i * 1.3 + 1.5), 0)
			tip += keep(a, tip.Position, 0) - tip.Position
			local H0, H1 = 0.7 * low * a.h, (1.35 + 0.25 * w) * low * low * a.h * (if i > 2 then 0.8 else 1)
			-- both run from the left to the right, so that the bright hem of the picture is at the foot of each
			local p, q = if side > 0 then root else tip, if side > 0 then tip else root
			b.a.WorldCFrame, b.b.WorldCFrame = p, q
			b.q.CurveSize0, b.q.CurveSize1 = 0.9 * a.r, 0.9 * a.r
			shine(b, p.Position, q.Position, if side > 0 then H0 else H1, if side > 0 then H1 else H0, if side > 0 then s else 0, if side > 0 then 0 else s, if side > 0 then 0.65 else 0.35, s)
		end
		if full and a.gy and every(a, "t1", 0.45, dt) then
			emit("star", a.k, CF(spot(a, rng:NextNumber(-0.9, 0.9), rng:NextNumber(0.1, 1), rng:NextNumber(-1, 1))), 1)
		end
	end,
	foot = function(a) -- the night flowers behind it
		if rng:NextNumber() < 0.7 then
			local at = behind(a)
			sprout({ "BloomA", "BloomB" }, at, a.k)
			emit("star", a.k * 0.8, CF(at + V3(0, 1.2 * a.k, 0)), 1)
		end
	end,
	land = function(a)
		for i = 1, 4 do
			sprout({ "BloomA", "BloomB" }, behind(a, if i % 2 == 0 then 1 else -1), a.k)
		end
	end,
	fly = function(a, cf, dt)
		if every(a, "t2", 0.10, dt) then
			wake(a, "star", a.k * 1.2, rng:NextNumber(-1, 1), rng:NextNumber(0, 1), 0.8, 1)
		end
	end,
	show = function(a) -- it opens a cloak of northern light, a star falls behind it, and where it falls its walk comes into flower
		a.unfold = true
		act(a, 3.2, function(u)
			a.flare = hump(u, 0.28, 0.66)
		end, function()
			a.flare, a.unfold = 0, nil
		end)
		local side = if rng:NextNumber() < 0.5 then -1 else 1
		gust(a, { secs = 0.95, width = 0.8, falls = true, color = cs(WHITE, rgb(150, 190, 255)), life = 0.5, path = function(u)
			local p, q, e = V3(3.4 * side * a.r, 2.2 * a.h + 7 * a.k, 2.6 * a.r), V3(1.2 * side * a.w, 1.5 * a.h, 1.7 * a.bl), u * u
			local r = V3(-0.3 * side * a.w, 0.1, 1.25 * a.bl)
			return p:Lerp(q, e):Lerp(q:Lerp(r, e), e)
		end, each = function(at, _, dt)
			if every(a, "t3", 0.04, dt) then
				emit("star", a.k * 1.3, CF(at), 1)
			end
		end, done = function()
			local at = behind(a)
			emit("star", a.k * 1.4, CF(at), 5)
			local function flower(p)
				sprout({ "BloomA", "BloomB" }, p + V3(rng:NextNumber(-0.5, 0.5) * a.w, 0, rng:NextNumber(-0.5, 0.5) * a.w), a.k * 1.15)
				emit("star", a.k, CF(p + V3(0, a.k, 0)), 1)
			end
			if a.gy then
				flower(at)
				flower(at)
			end
			along(a, 1.2, false, flower)
		end })
	end,
	drop = function(a)
		for _, b in a.it.sail or {} do
			shine(b, a.pos, a.pos, 0, 0, 0, 0)
			give("curtain", b)
		end
		a.it.sail = nil
	end,
}

TIER.Eternal = {
	make = function(a)
		a.it.hands, a.it.cogs = { bit("HandS"), bit("HandL") }, { bit("CogA"), bit("CogB") }
		a.it.hist, a.it.head = {}, 0
	end,
	each = function(a, dt, now, full)
		local it = a.it
		-- a clock without a clock: its two hands turn behind the pet, seen past its outline from wherever one stands. The long
		-- one jumps from minute to minute and quivers there, the loose cogs in the air jump with it
		local beat = now * 1.6 + a.seed
		local n, f = floor(beat), beat % 1
		local tick = n + (if f < 0.16 then out(f / 0.16) else 1 + 0.16 * math.exp(-(f - 0.16) * 11) * sin((f - 0.16) * 52)) - 1
		local turn = -(tick * TAU / 60 * 2.5) + (a.wind or 0)
		local mid = a.cf * V3(0, 0.5 * a.h, 0) + V3(0, (if a.low then 0.12 else 0.3) * a.h, 0)
		local eye = workspace.CurrentCamera.CFrame.Position
		local flat = (eye - mid) * V3(1, 0, 1)
		local axle = CFrame.lookAt(mid, mid - flat) * CF(0, 0, -(a.r + 0.2 * a.k)) -- beyond the pet, square to the eye
		axle = axle.Rotation + keep(a, axle.Position) -- and never beyond the fence
		-- the long hand is 1.75 studs long: from its axle it just clears the ground, and in a pen it reaches little over its head
		local L = (if a.low then max(0.42 * a.h + 0.5 * a.k, 0.8 * a.r + 0.8 * a.k) else 0.4 * a.h + 1.6 * a.k) / 1.75 * (1 + 0.12 * (a.flare or 0))
		put(it.hands[1], axle * ANG(0, 0, turn / 12 + a.seed), L * 1.1, a.see)
		put(it.hands[2], axle * CF(0, 0, 0.12 * L) * ANG(0, 0, turn), L, a.see)
		for i, b in it.cogs do
			local g = a.seed + now * (if i == 1 then 0.35 else -0.5) + i * 2.6
			put(b, CF(orbit(a, g, if i == 1 then 1.0 else 0.7, 0.46 + 0.24 * sin(now * 0.8 + i * 2.2))) * ANG(0, g, 0) * ANG(0.25, 0, (if i == 1 then -1 else 1.4) * turn * 5), 1.15 * a.k * a.near, a.see)
		end
		-- where it was a moment ago, twice
		local want = a.echo and (0.85 * clamp(a.sp / (2.5 * a.k), 0, 1) + 0.6 * (a.flare or 0)) * a.see or 0
		if want > 0.02 or (it.g1 and it.g1.al > 0) then
			local src = sources(a)
			if not it.g1 then
				it.g1, it.g2 = copy(a), copy(a)
			end
			it.head = it.head % 40 + 1
			local h = it.hist[it.head] or {}
			it.hist[it.head] = h
			h.t, h.r = now, a.root.CFrame
			for i, p in src do
				h[i] = h.r:ToObjectSpace(p.CFrame)
			end
			local gap = 2.9 * a.k * (if a.by then 0.4 else 1) * (1 + 0.4 * (a.flare or 0)) -- studs between the pet and its image, and between the images
			for j, e in { it.g1, it.g2 } do
				local al = min(1, want) * (if j == 1 then 0.95 elseif a.by then 0 else 0.7) -- solid enough to know the pet by its stripes; beside a player the second would stand before the camera
				thin(e, a, al)
				if al > 0.02 then
					local k, back = it.head, now - clamp(gap / max(a.sp, 1), 0.06, 0.32) * j
					for _ = 1, 38 do -- the newest pose that is old enough
						local x = it.hist[k]
						if not x or x.t <= back then
							break
						end
						k = (k - 2) % 40 + 1
					end
					local x = it.hist[k] or h
					local r = if a.gy and not a.by then x.r else h.r + a.cf:VectorToWorldSpace(V3(0, 0, gap * j)) -- in flight the frames lie studs apart
					for i, p in e.parts do
						if x[i] then
							move(p, r * x[i])
						end
					end
				end
			end
		end
	end,
	fly = function(a, cf, dt)
		if every(a, "t2", 0.06, dt) then
			wake(a, "sand", a.k * 1.3, rng:NextNumber(-0.8, 0.8), rng:NextNumber(0, 1), 0.9, 1)
		end
	end,
	foot = function(a) -- the works under the world show for a moment where it trod, and sand runs up from there
		if rng:NextNumber() < 0.6 then
			local at = behind(a)
			sprout({ "CogA", "CogB" }, at, a.k)
			emit("sand", a.k, CF(at), 3)
		end
	end,
	land = function(a)
		for i = 1, 3 do
			sprout({ "CogA", "CogB" }, behind(a, if i % 2 == 0 then 1 else -1), a.k)
		end
	end,
	show = function(a) -- the hands run back two whole turns and stop dead; its steps give back their sand
		local w0 = a.wind or 0
		sfx(a, "TimeStop", 0.16)
		act(a, 2.2, function(u)
			a.flare = hump(u, 0.15, 0.7)
			a.wind = w0 + 2 * TAU * (if u < 0.62 then ease(u / 0.62) else 1)
		end, function()
			a.flare = 0
		end)
		along(a, 1.3, false, function(at)
			emit("sand", a.k * 1.4, CF(at), 5)
			sprout({ "CogA", "CogB" }, at, a.k)
		end)
	end,
	drop = function(a)
		for _, e in { a.it.g1, a.it.g2 } do
			e.model:Destroy()
		end
	end,
}

-- the stones that float round a Cosmic pet, each on a way of its own, so they never stand in a ring: piece, size, how far off
-- its sides, how high (a share of its height), radians a second
local STONES = { { "StoneA", 0.9, 0.5, 0.30, 0.42 }, { "StoneB", 1.05, 0.85, 0.66, -0.31 }, { "StoneC", 1.0, 0.45, 0.80, 0.66 }, { "StoneA", 0.68, 0.9, 0.50, -0.54 }, { "StoneB", 0.85, 0.55, 0.16, 0.27 } }
TIER.Cosmic = {
	make = function(a)
		a.it.rocks, a.it.tail = {}, { take("tail") }
		for i = 1, if TOUCH then 4 else #STONES do
			a.it.rocks[i] = bit(STONES[i][1])
		end
	end,
	each = function(a, dt, now, full)
		local it = a.it
		local g = a.pull or 0 -- its gravity: over 0 it draws everything in, under 0 it lets go
		local mid = a.cf * V3(0, 0.5 * a.h, 0) + V3(0, 0.1 * a.h, 0)
		it.air = clamp((it.air or 0) + (if a.gy then -dt else dt) * 2, 0, 1)
		if it.air > 0 and not it.ring then
			it.ring = quad("aura_ring", true)
			for _, d in it.ring.d do
				d.Color3 = rgb(226, 196, 255)
			end
		end
		if it.ring then -- a planet's ring opens round it only where nobody walks, and leans open to who flies behind
			lay(it.ring, CF(mid) * ANG(0, a.yaw + 0.4 * sin(now * 0.5 + a.seed), 0) * ANG(0.66 + 0.07 * sin(now * 0.6 + a.seed), 0, 0) * ANG(0, now * 0.7, 0),
				(2.6 * a.r + 1.1 * a.k) * (0.4 + 0.6 * out(it.air)) * (1 - 0.16 * g), it.air * a.see)
		end
		for i, b in it.rocks do
			local s = STONES[i]
			put(b, CF(orbit(a, a.seed + i * 2.4 + now * s[5] * (1 + 2 * max(g, 0)), s[3] * (1 - (if g > 0 then 0.8 else 0.3) * g), s[4] + 0.08 * sin(now * 0.9 + i * 1.7))) * ANG(now * 0.6 + i, now * s[5] * 1.7, i), s[2] * a.k * a.near, a.see)
		end
		draw(it.tail[1], a.cf * CF(0, 0.42 * a.h, 0.8 * a.l), 0.36 * a.h, full and a.pen ~= nil and a.sp > 1.2 and a.see > 0.5, a.sp, 2 * a.l) -- beside a player it would run into the camera
		if full and a.pen and a.sp > 1.2 and every(a, "t4", 0.06, dt) then -- a short tail of stars, as long as the pet
			emit("comet", a.k, a.cf * CF(rng:NextNumber(-0.6, 0.6) * a.w, rng:NextNumber(0.15, 0.7) * a.h, 0.9 * a.l) * ANG(math.pi / 2, 0, 0), 1)
		end
		if full and every(a, "t1", 0.26, dt) then -- star dust falls toward it, from close by
			local at = orbit(a, rng:NextNumber() * TAU, 1.2, rng:NextNumber(0.2, 0.9))
			emit("fall", a.k, CFrame.lookAt(at, mid) * ANG(-math.pi / 2, 0, 0), 1)
		end
	end,
	land = function(a) -- stones lose their weight round its feet, hang a while and drop
		for i = 1, 4 do
			sprout({ "StoneA", "StoneB", "StoneC" }, behind(a, if i % 2 == 0 then 1 else -1), a.k)
		end
	end,
	fly = function(a, cf, dt)
		if every(a, "t2", 0.09, dt) then
			wake(a, "fall", a.k * 0.8, rng:NextNumber(-1.2, 1.2), rng:NextNumber(0, 1), 1, 1)
		end
	end,
	show = function(a) -- gravity draws the stones in, holds, and lets them go
		local gone = false
		act(a, 2.4, function(u, dt)
			a.pull = if u < 0.42 then ease(u / 0.42) elseif u < 0.56 then 1 + 0.04 * sin(u * 90) elseif u < 0.68 then 1 - 1.55 * out((u - 0.56) / 0.12) else -0.55 * (1 - ease((u - 0.68) / 0.32))
			if u < 0.5 and every(a, "t3", 0.05, dt) then
				local mid = a.cf * V3(0, 0.5 * a.h, 0)
				emit("fall", a.k, CFrame.lookAt(orbit(a, rng:NextNumber() * TAU, 1.6, rng:NextNumber(0.05, 0.95)), mid) * ANG(-math.pi / 2, 0, 0), 1)
			end
			if u >= 0.56 and not gone then
				gone = true
				scatter("nova", a.k * a.near, a.cf * V3(0, 0.5 * a.h, 0), 12, 0.6 * a.r, 1.5)
				if a.gy then
					TIER.Cosmic.land(a)
				end
			end
		end, function()
			a.pull = 0
		end)
	end,
}

local SPLIT = { "SplintA", "SplintB", "SplintC" }
TIER.Supreme = {
	foot = function(a) -- crystal breaks out of the grass behind it
		if rng:NextNumber() < 0.8 then
			local at = behind(a)
			sprout(SPLIT, at, a.k)
			emit("glint", a.k * 0.8, CF(at + V3(0, 1.2 * a.k, 0)), 1)
		end
	end,
	land = function(a)
		for i = 1, 4 do
			sprout(SPLIT, behind(a, if i % 2 == 0 then 1 else -1), a.k)
		end
	end,
	make = function(a)
		a.it.shard = { bit("ShardA"), bit("ShardB"), bit("ShardC"), bit("ShardA"), bit("ShardB") }
		for _, b in a.it.shard do
			b.p.Material, b.p.Reflectance = Enum.Material.SmoothPlastic, 0.12
		end
		a.it.bow = trail({ tex = "aura_bow", life = 1.2, len = 8, light = 0.1, flat = true, alpha = { 0, 0, 0.55, 0.1, 1, 1 }, taper = { 0, 0.7, 0.3, 1, 1, 1.25 } })
	end,
	each = function(a, dt, now, full)
		local it = a.it
		local fl = a.flare or 0
		for i, b in it.shard do
			local g = now * (0.75 + 1.2 * fl) + a.seed + TAU * i / 5
			local at = orbit(a, g, (0.9 + 0.25 * sin(now * 1.3 + i * 2)) * (1 + 0.3 * fl), 0.42 + 0.18 * sin(now * 1.1 + i * 2.4) + 0.08 * fl)
			put(b, CF(at) * ANG(0, now * 2.2 + i, 0.25 * sin(now + i)), 1.6 * a.k * a.near, a.see)
			if full and every(a, i, 2.4, dt) then
				emit("glint", a.k * 0.7, CF(at + V3(0, 0.4 * a.k, 0)), 1)
			end
		end
		if full and a.gy and a.rest > 0.8 and every(a, "t1", 2.8, dt) then
			sprout(SPLIT, behind(a, if rng:NextNumber() < 0.5 then 1 else -1), a.k * 0.8)
		end
		draw(it.bow, a.cf * CF(0, 0.02 * a.h, 0.4 * a.r), 1.5 * a.r, full and a.gy == nil and a.sp > 3, a.sp, 9 * a.k)
	end,
	show = function(a) -- white light comes down behind it and leaves as a fan of colours
		local down, fan = take("ray"), {}
		down.q.Color = ColorSequence.new(WHITE)
		for i, c in RAINBOW do
			fan[i] = take("hue")
			fan[i].q.Color = ColorSequence.new(WHITE:Lerp(c, 0.8), c)
		end
		local lift = if a.by then 3.5 else 0 -- beside its player it opens before his wings, and away from him
		down.q.ZOffset = lift
		for _, b in fan do
			b.q.ZOffset = lift
		end
		act(a, 2.3, function(u)
			local cam = workspace.CurrentCamera.CFrame
			local mid = a.cf * V3(0, 0.6 * a.h, 0)
			local from = V3(-3, 15, 2)
			if a.by then -- beyond this one are its player's wings: here the fan opens over its back
				mid, from = a.back * V3(0, 0.55 * a.h, -0.35 * a.bl), ANG(0, a.turn, 0) * V3(-4, 15, -4)
			else
				mid += ((mid - cam.Position) * V3(1, 0, 1) + V3(0, 0, 0.001)).Unit * (a.r + 0.3 * a.k) -- beyond the pet from wherever one stands, so the pet and its name are before it
			end
			local q0, q = hump(clamp(u / 0.75, 0, 1), 0.2, 0.75) * (if a.packed then 0.6 else 1), hump(clamp((u - 0.16) / 0.84, 0, 1), 0.22, 0.6)
			a.flare = q
			local air = not a.low -- in a flight one sees the pet from behind, as tall as it is, and much that is bright round it: there the fan is larger than the pet and keeps its colours to the tips
			local long, w = if air then max(a.r, 0.5 * a.h) + 6 * a.k else a.r + 3.4 * a.k, if air then 1.85 * a.k else a.k
			shine(down, mid + from * a.k * (1.4 - 0.4 * out(q0)), mid, 0.9 * w, 1.2 * w, 0.55 * q0 * a.see, 0.9 * q0 * a.see)
			for i, b in fan do -- it opens like a peacock's tail
				local g = ((i - 4) * 0.33 + (if a.by then 0.5 else 0)) * out(q)
				local dir = cam.RightVector * sin(g) + cam.UpVector * cos(g)
				shine(b, mid, mid + dir * long * out(q) * a.near, 0.4 * w, 2.6 * w * a.near, 0.95 * q * a.see, 0, if air then 0.8 else 0.6, 0.85 * q * a.see)
			end
		end, function()
			a.flare = 0
			shine(down, a.pos, a.pos, 0, 0, 0, 0)
			down.q.ZOffset = 0
			give("ray", down)
			for _, b in fan do
				shine(b, a.pos, a.pos, 0, 0, 0, 0)
				b.q.ZOffset = 0
				give("hue", b)
			end
		end)
		along(a, 0.9, false, function(at)
			sprout(SPLIT, at, a.k * 1.15)
			emit("glint", a.k, CF(at + V3(0, a.k, 0)), 1)
		end)
	end,
}

local ART = require(script.Parent.Parent:WaitForChild("UI"):WaitForChild("TierArt"))
local EYE = ART.eye -- Secret's eye is a book of frames in the menus' picture
local function page(q, r, i) -- frame i of r, a row of TierArt
	if i ~= q.i then
		q.i = i
		for _, d in q.d do
			d.UVOffset = Vector2.new((r[2] + i % r[6] * r[4]) / 1024, (r[3] + floor(i / r[6]) * r[5]) / 1024)
		end
	end
end
local function cut(r)
	local q = quad(r[1], true)
	for _, d in q.d do
		d.UVScale = Vector2.new(r[4] / 1024, r[5] / 1024)
	end
	page(q, r, 0)
	return q
end
local function eye()
	return cut(EYE)
end
local function gaze(q, see) -- 0 shut .. 1 wide open
	local n = EYE[6] * EYE[7]
	page(q, EYE, clamp(floor(see * (n - 1) + 0.5), 0, n - 1))
end

local BLACK = { "SliverA", "SliverB" }
local function crack(a, at, wide) -- the ground cracks under the pet, never longer than the pet, and heals behind it
	local k = a.l / 2.5
	emit(if wide then "chasm" else "rift", k, CF(keep(a, at, (if wide then 2.2 else 1.6) * k) + V3(0, 0.07, 0)) * ANG(0, a.yaw, 0), 1)
end
local function under(a)
	crack(a, V3(a.pos.X, a.gy, a.pos.Z), true)
end
local function seam(a) -- a tear in the air behind it, half as high as the pet and below its name
	emit("seam", a.h * rng:NextNumber(0.13, 0.2), CF(behind(a) + V3(0, rng:NextNumber(0.3, 0.5) * a.h, 0)), 1)
end
TIER.Secret = {
	make = function(a)
		a.it.gone = rng:NextNumber(2, 5)
	end,
	foot = function(a, at)
		if every(a, "t4", 2, 1) then -- a crack is two steps long; now and then a piece of the ground stands up where it was
			crack(a, at - ANG(0, a.yaw, 0) * V3(0, 0, 0.45 * a.l))
			if rng:NextNumber() < 0.4 then
				sprout(BLACK, behind(a, 0.7), a.k)
			end
		elseif not a.by then -- the air tears where it went through; beside a player the camera would run into it
			seam(a)
		end
	end,
	land = function(a)
		under(a)
		sprout(BLACK, behind(a, 0.8), a.k)
		sprout(BLACK, behind(a, -0.8), a.k)
	end,
	each = function(a, dt, now, full)
		local it = a.it
		if full and a.gy and a.rest > 0.5 then
			if every(a, "t1", 2.8, dt) then
				under(a)
			end
			if not it.away and every(a, "t5", 0.7, dt) then -- where it stands the air does not hold for long either
				seam(a)
			end
		end
		-- it is not quite here: for a few hundredths of a second there is nothing where it stood
		it.gone -= dt
		local out_ = full and (it.away or it.gone < 0 and (it.gone > -0.07 or (it.gone < -0.13 and it.gone > -0.18))) or false
		if out_ ~= (it.out == true) then
			it.out = out_
			for _, p in sources(a) do
				p.LocalTransparencyModifier = if out_ then 1 else 0
			end
			if out_ or it.eye then
				for _ = 1, 3 do
					emit("slip", a.k, a.cf * CF(0, rng:NextNumber(0.1, 1) * a.h, 0) * ANG(0, 0, if rng:NextNumber() < 0.5 then math.pi / 2 else -math.pi / 2), 1)
				end
			end
		end
		if it.gone < -0.2 then
			it.gone = rng:NextNumber(2.6, 6)
		end
	end,
	fly = function(a, cf, dt)
		if every(a, "t2", 0.22, dt) then
			wake(a, "slip", a.k * 0.7, rng:NextNumber(-0.6, 0.6), rng:NextNumber(0.1, 0.9), 0.6, 1)
		end
		if every(a, "t3", 0.3, dt) then -- the sky cracks where it flew
			wake(a, "tear", a.k, rng:NextNumber(-0.7, 0.7), rng:NextNumber(0, 0.9), 0.9, 1)
		end
	end,
	show = function(a) -- three of it, for a moment: two step out sideways and snap back, over ground that breaks under it. Then there is none: the air splits where it stood, and what lives behind the world looks out
		if a.gy then
			under(a)
			for i = 1, 3 do
				sprout(BLACK, behind(a, if i == 1 then -0.8 else 0.9), a.k)
			end
		end
		sources(a)
		local it = a.it
		it.eye = it.eye or eye()
		local size = clamp(floor(2 * a.r / 2.3 + 0.5), 1, 6) / 2 -- in the halves `emit` has: as wide as the pet is long
		local function look(al) -- the eye, turned to the camera
			local mid = a.cf * V3(0, 0.52 * a.h, 0)
			if a.by then -- before its player's wings, which reach over the pet's place
				mid += a.back.LookVector * 0.9 * a.bl
			end
			lay(it.eye, CFrame.lookAt(mid, workspace.CurrentCamera.CFrame.Position + V3(0, 0, 0.001)) * ANG(-math.pi / 2, 0, 0) * HALF, 4.3 * size, al, 4.3 * size * EYE[5] / EYE[4])
			return mid
		end
		local e1, e2 = copy(a, rgb(0, 214, 196)), copy(a, rgb(226, 40, 160))
		act(a, 0.95, function(u, dt)
			local step = if u < 0.2 then out(u / 0.2) elseif u < 0.72 then 1 + 0.10 * (floor(u * 40) % 3 - 1) else 1 - ease((u - 0.72) / 0.28)
			a.flare = step
			look(0.03) -- the engine sharpens a picture only while it is drawn: as good as clear it already stands inside the pet
			for j, e in { e1, e2 } do
				thin(e, a, 0.62 * a.see * (if floor(u * 34) % 5 == 0 then 0.25 else 1))
				local d = workspace.CurrentCamera.CFrame.RightVector * (if j == 1 then 1 else -1) * step * (0.9 * a.r + 0.9 * a.k) * a.near
				for i, p in e.parts do
					local s = a.src[i]
					if s then
						move(p, s.CFrame + d)
					end
				end
			end
			if every(a, "t3", 0.07, dt) then
				emit("slip", a.k * 1.2, a.cf * CF(0, rng:NextNumber(0, 1.1) * a.h, 0) * ANG(0, 0, if rng:NextNumber() < 0.5 then math.pi / 2 else -math.pi / 2), 1)
			end
		end, function()
			a.flare = 0
			e1.model:Destroy()
			e2.model:Destroy()
			look(0)
			if a.dead or a.see < 0.3 then
				return
			end
			local slit = false
			act(a, 1.15, function(u)
				it.away = u < 0.86
				-- it opens, looks to the left, to the right, and shuts
				local i = if u < 0.20 then 0 elseif u < 0.32 then (u - 0.20) / 0.12 * 5 elseif u < 0.44 then 5 elseif u < 0.57 then 6 elseif u < 0.70 then 7 else 5 * (1 - min(1, (u - 0.70) / 0.13))
				gaze(it.eye, i / 8)
				local mid = look(if it.out and u > 0.20 and u < 0.84 then 1 else 0.03)
				if not slit then
					slit = true
					emit("slit", size, CF(mid), 1)
				end
			end, function()
				it.away = nil
				look(0)
			end)
		end)
	end,
	drop = function(a)
		for _, p in a.src or {} do
			p.LocalTransparencyModifier = 0
		end
	end,
}

local function lightwings() -- two pairs: the great ones, then the small ones
	local list = {}
	for i = 1, 4 do
		local q = quad("aura_lightwing", true)
		for j, d in q.d do -- the far face shows the mirror image, as with Mythic's
			d.UVScale, d.UVOffset = Vector2.new(0.5, 1), Vector2.new(0.5 * (j - 1), 0)
		end
		list[i] = q
	end
	return list
end
TIER.Ascended = {
	make = function(a)
		a.it.vane = { take("vane"), take("vane") }
		a.it.pair = lightwings()
	end,
	foot = function(a) -- what it trod on goes up
		emit("rise", a.k, CF(behind(a) + V3(0, 0.3 * a.k, 0)), 1)
	end,
	land = function(a, at)
		scatter("rise", a.k, at + V3(0, 0.3 * a.k, 0), 4, a.r, 0.3)
	end,
	each = function(a, dt, _, full)
		local on = full and a.sp > (if a.low then 1 else 3) and not a.by
		for i, r in a.it.vane do
			local side = if i == 1 then 1 else -1
			draw(r, a.cf * CF(0.75 * side * a.wide, 0.62 * a.h, 0.5 * a.l), (if a.low then 0.45 else 0.8) * a.k, on, a.sp, (if a.low then 3.5 else 10) * a.k)
		end
		if full and a.gy and a.rest > 0.5 and every(a, "t1", 1.1, dt) then
			emit("rise", a.k * 0.8, CF(orbit(a, rng:NextNumber() * TAU, 0.3, 0.1)), 1)
		end
	end,
	fly = function(a, _, dt)
		if every(a, "t2", 0.16, dt) then
			wake(a, "plume", a.k, rng:NextNumber(-0.8, 0.8), rng:NextNumber(0.2, 0.9), 0.8, 1)
		end
	end,
	show = function(a) -- light comes down on it and opens behind it as two pairs of wings, one after the other; they beat once and everything it trod on rises
		a.hold = 3.2
		local ray, let = take("ray"), false
		ray.q.Color = cs(WHITE, rgb(170, 208, 255))
		act(a, 3.2, function(u)
			local sky = hump(u, 0.2, 0.75) * (if a.packed then 0.6 else 1) * a.see
			local mid = a.cf * V3(0, 0.6 * a.h, 0)
			shine(ray, mid + V3(-2, 15, 2) * a.k, mid, 1.6 * a.k, 2.4 * a.k, 0.35 * sky, 0.75 * sky)
			local size = (1.7 * a.r + 0.9 * a.k) * (if a.by then 0.6 elseif a.packed then 0.7 elseif a.pen then 0.95 else 1.25)
			local stroke = if u < 0.42 then -0.25 * ease(clamp((u - 0.3) / 0.12, 0, 1)) elseif u < 0.5 then -0.25 + 0.6 * ease((u - 0.42) / 0.08) else 0.35 * (1 - ease(clamp((u - 0.5) / 0.25, 0, 1)))
			for i, q in a.it.pair do
				local side, small = if i % 2 == 1 then 1 else -1, i > 2
				local late = if small then 0.07 else 0
				local open = out(clamp((u - late) / 0.2, 0, 1)) * (1 - ease(clamp((u - 0.76 + late) / 0.22, 0, 1)))
				-- on the ground they lie back and spread flat like Mythic's, so the name stands free over them
				local at, g = a.cf * V3(0.12 * side * a.r, 0.62 * a.h, if a.low then 0.35 * a.l else 0), a.yaw
				if a.by then
					g = a.turn + math.pi
					at = a.cf * V3(0, 0.62 * a.h, 0.2 * a.l) + ANG(0, g, 0) * V3(0.12 * side * a.r, 0, 0)
				end
				local roll = (if a.by then -0.35 elseif a.low then -0.6 else -0.35) - (if small then 0.8 else 0) - 0.7 * (1 - open) + stroke * (if small then 0.6 else 1)
				board(q, at, g, side, roll, if a.low then 0.6 else 0, size * (if small then 0.68 else 1) * (0.3 + 0.7 * open), 0.40, 0.94 * min(1, open * 2) * a.see)
			end
			if u > 0.46 and not let and a.gy then
				let = true
				scatter("rise", a.k * 1.2, V3(a.pos.X, a.gy + 0.3 * a.k, a.pos.Z), 4, a.r, 0.3)
				along(a, 0.8, false, function(at)
					emit("rise", a.k * 1.2, CF(at + V3(0, 0.3 * a.k, 0)), 1)
				end)
			end
		end, function()
			for _, q in a.it.pair or {} do
				lay(q, PARK, 1, 0)
			end
			shine(ray, a.pos, a.pos, 0, 0, 0, 0)
			give("ray", ray)
		end)
	end,
}

local BASALT = { "CoalA", "CoalB" }
local function burn(a, at, wide) -- the ground breaks under the pet, never longer than the pet, burns and grows over behind it
	local k = a.l / 2.5
	emit(if wide then "maw" else "scorch", k, CF(keep(a, at, (if wide then 1.4 else 1) * k) + V3(0, 0.07, 0)) * ANG(0, a.yaw, 0), 1)
end
TIER.Primordial = {
	foot = function(a, at)
		if every(a, "t4", 2, 1) then -- a burn is two steps long
			burn(a, at - ANG(0, a.yaw, 0) * V3(0, 0, 0.45 * a.l))
			if rng:NextNumber() < 0.5 then
				sprout(BASALT, behind(a, 0.8), a.k)
			end
		else
			emit("cinder", a.k, CF(at + V3(0, 0.3, 0)), 1)
		end
	end,
	land = function(a, at)
		burn(a, at, true)
		for i = 1, 3 do
			sprout(BASALT, behind(a, if i % 2 == 0 then -0.9 else 0.9), a.k)
		end
		scatter("cinder", a.k, at, 3, a.r * 0.6, 0.6)
	end,
	each = function(a, dt, _, full)
		if full and a.gy and a.rest > 0.5 then -- it stands on its own fire, and that breathes
			if every(a, "t1", 2.6, dt) then
				burn(a, V3(a.pos.X, a.gy, a.pos.Z), true)
				if rng:NextNumber() < 0.5 then
					sprout(BASALT, behind(a, if rng:NextNumber() < 0.5 then 1 else -1), a.k * 0.8)
				end
			end
			if every(a, "t5", 0.45, dt) then
				emit("cinder", a.k, CF(orbit(a, rng:NextNumber() * TAU, 0.2, 0.15)), 1)
			end
		end
	end,
	fly = function(a, _, dt)
		if every(a, "t2", 0.3, dt) then
			wake(a, "cinder", a.k * 1.2, rng:NextNumber(-0.7, 0.7), rng:NextNumber(0.2, 0.8), 0.9, 1)
		end
		if every(a, "t3", 0.6, dt) then -- the sky burns through where it flew
			wake(a, "scorch", a.k * 0.9, rng:NextNumber(-0.7, 0.7), rng:NextNumber(0, 0.9), 0.9, 1)
		end
	end,
	show = function(a) -- the ground under it heaves twice, then fire breaks out behind it in three jets, and basalt stands up in all its steps
		local jets, blown, beats = {}, false, 0
		for i = 1, 3 do
			jets[i] = take("hue")
			jets[i].q.Color = cs(rgb(255, 246, 196), rgb(255, 150, 30), rgb(226, 40, 10))
			jets[i].q.ZOffset = if a.by then 3.5 else 0 -- as with Supreme's fan
		end
		act(a, 3, function(u)
			local n = if u > 0.17 then 2 else 1
			if n > beats and a.gy then
				beats = n
				burn(a, V3(a.pos.X, a.gy, a.pos.Z), true)
				scatter("cinder", a.k * (0.7 + 0.3 * n), a.cf.Position, 1, a.r * 0.7, 0.6)
			end
			local cam = workspace.CurrentCamera.CFrame
			local foot = a.cf * V3(0, if a.gy then 0 else 0.5 * a.h, 0)
			local far = if a.by then a.back.LookVector * (0.6 * a.bl) else ((foot - cam.Position) * V3(1, 0, 1) + V3(0, 0, 0.001)).Unit * (a.r + 0.3 * a.k) -- beyond the pet, so the pet and its name are before it
			for i, b in jets do
				local q = hump(clamp((u - 0.33 - 0.05 * i) / 0.5, 0, 1), 0.12, 0.45)
				local lean = (i - 2) * 0.34 + 0.05 * sin(u * 40 + i * 2)
				local p0 = foot + far + cam.RightVector * ((i - 2) * 0.55 * a.r * a.near)
				local dir = Vector3.yAxis * cos(lean) + cam.RightVector * sin(lean)
				shine(b, p0, p0 + dir * (a.r + (if i == 2 then 5 else 3.6) * a.k) * out(q) * a.near, 0.9 * a.k, 2.3 * a.k * a.near, 0.95 * q * a.see, 0, 0.6, 0.85 * q * a.see)
			end
			if u > 0.36 and not blown then
				blown = true
				scatter("cinder", a.k * 1.4, foot + far * 0.8, 3, a.r, 0.7)
				along(a, 1.2, false, function(at)
					if rng:NextNumber() < 0.6 then
						burn(a, at)
					else
						sprout(BASALT, at, a.k * 1.15)
					end
				end)
			end
		end, function()
			for _, b in jets do
				shine(b, a.pos, a.pos, 0, 0, 0, 0)
				b.q.ZOffset = 0
				give("hue", b)
			end
		end)
	end,
}
TierAura.TIER = TIER

-- a new pet of the five rarest tiers: what opens over its pen --------------------------------------------------------
-- o: sky (the pen's middle, on its grass), at (the pet that has come, wherever it walks meanwhile), face (toward the pad), a
-- (the pet, for `act`). Each returns its length and a step(u, t, dt), and what to tidy up. What it lets go it lets go into the pet

local ARRIVE = {}

ARRIVE.Cosmic = function(o) -- a galaxy opens, pours its stars into the pet, and goes in after them
	local disc, glow = quad("aura_galaxy", true), quad("vfx_glow", true)
	for _, d in glow.d do
		d.Color3 = rgb(236, 130, 255)
	end
	local arms, hit = {}, false
	for i = 1, 5 do
		arms[i] = take("ray")
		arms[i].q.Color = cs(rgb(255, 226, 255), rgb(170, 110, 255))
	end
	return 5, function(_, t)
		local open, fall = out(clamp(t / 1.3, 0, 1)), ease(clamp((t - 3.1) / 0.65, 0, 1))
		local size = (5 + 78 * open) * (1 - 0.94 * fall)
		local mid = (o.sky + V3(0, 46, 0)):Lerp(o.at, fall)
		local spin = 5 * out(clamp(t / 2, 0, 1)) + t * 0.5 + 6 * fall
		local gone = clamp((4.0 - t) / 0.25, 0, 1)
		local cf = CFrame.lookAt(mid, mid + o.face) * ANG(0.6 * (1 - fall), 0, 0) -- its face leans down to who stands at the pad
		lay(disc, cf * ANG(0, spin, 0), size, min(1, t * 3) * gone)
		lay(glow, cf * CF(0, -0.4, 0), size * 0.9, 0.7 * min(1, t * 2) * gone)
		for i, b in arms do -- its arms run down into the pen like water
			local q = hump(clamp((t - 1.0 - i * 0.12) / 2.4, 0, 1), 0.3, 0.75)
			local g = -spin * 0.6 + TAU * i / 5
			local p0 = (cf * CF(sin(g) * size * 0.40, 0, cos(g) * size * 0.40)).Position
			b.a.CFrame, b.b.CFrame = CF(p0) * ANG(0, g, -1.2), CF(o.at) * ANG(0, g + 2, 1.4)
			b.q.CurveSize0, b.q.CurveSize1, b.q.Segments = 16, 9, 14
			shine(b, p0, p0:Lerp(o.at, q), 3.4, 0.9, 0.9 * q, 0.5 * q)
		end
		if t > 0.8 and t < 3.4 and every(o, "t1", 0.05, 1 / 60) then
			local g, R = rng:NextNumber() * TAU, rng:NextNumber(0.2, 1) * size * 0.45
			local p0 = (cf * CF(sin(g) * R, 0, cos(g) * R)).Position
			emit("fall", 3, CFrame.lookAt(p0, o.at) * ANG(-math.pi / 2, 0, 0), 1)
		end
		if t > 3.72 and not hit then
			hit = true
			scatter("glint", 3, o.at, 10, 5, 1.2)
			o.land({ "StoneA", "StoneB", "StoneC" })
		end
	end, function()
		disc.p:Destroy()
		glow.p:Destroy()
		for _, b in arms do
			shine(b, o.at, o.at, 0, 0, 0, 0)
			b.q.CurveSize0, b.q.CurveSize1, b.q.Segments = 0, 0, 1
			give("ray", b)
		end
	end
end

ARRIVE.Supreme = function(o) -- white light strikes a crystal in the sky and opens in seven colours, which close on the pet
	local gem, down, fan, hit = bit("ShardB"), take("ray"), {}, false
	down.q.Color = ColorSequence.new(WHITE)
	for i, c in RAINBOW do
		fan[i] = take("hue")
		fan[i].q.Color = ColorSequence.new(WHITE:Lerp(c, 0.85), c)
	end
	local side = o.face:Cross(Vector3.yAxis).Unit
	return 5.2, function(_, t)
		local mid = o.sky + V3(0, 25 + 0.8 * sin(t * 2), 0)
		local down_ = (o.at - mid).Unit
		local q = out(clamp((t - 0.15) / 0.5, 0, 1)) * (1 - ease(clamp((t - 4.0) / 0.5, 0, 1)))
		put(gem, CF(mid) * ANG(0, t * 2.4, 0.18), 16 * q, 0.97 * min(1, q * 2))
		local beamOn = hump(clamp(t / 4.4, 0, 1), 0.06, 0.9)
		shine(down, mid + V3(0, 190, 0) + side * 40, mid, 11, 5, 0.9 * beamOn, beamOn)
		local open = out(clamp((t - 0.7) / 1.0, 0, 1))
		local fold = ease(clamp((t - 3.4) / 0.75, 0, 1))
		for i, b in fan do -- it stands open like a peacock's tail, sways, then folds down on the pen
			local g = (i - 4) * (0.33 * open + 0.03 * sin(t * 1.4 + i)) * (1 - fold)
			local dir = (Vector3.yAxis * cos(g) + side * sin(g)) * (1 - fold) + down_ * fold
			local L = (118 * open) * (1 - fold) + (o.at - mid).Magnitude * fold
			shine(b, mid, mid + dir * L, 3, 24 - 20 * fold, 0.95 * open, 0.30 * open * (1 - fold) + 0.6 * fold * clamp((4.4 - t) * 3, 0, 1))
			if t > 4.25 then
				shine(b, mid, mid, 0, 0, 0, 0)
			end
		end
		if t > 4.1 and not hit then
			hit = true
			scatter("glint", 3, o.at, 10, 5, 1.1)
			o.land(SPLIT)
		end
	end, function()
		if gem then
			gem.p:Destroy()
		end
		shine(down, o.at, o.at, 0, 0, 0, 0)
		give("ray", down)
		for _, b in fan do
			shine(b, o.at, o.at, 0, 0, 0, 0)
			give("hue", b)
		end
	end
end

ARRIVE.Secret = function(o) -- the sky over the pen cracks in three blows, and something behind it looks down
	local dark, panes, lid, broke = quad("vfx_glow", true), {}, eye(), 0
	for _, d in dark.d do
		d.Color3 = rgb(4, 26, 34)
	end
	for i = 1, 3 do
		panes[i] = quad("aura_crack", true)
	end
	return 5.4, function(_, t)
		local mid = o.sky + V3(0, 33, 0)
		local cf = CFrame.lookAt(mid, mid + o.face * 3 - Vector3.yAxis) * ANG(-math.pi / 2, 0, 0)
		local heal = ease(clamp((t - 4.0) / 0.45, 0, 1))
		if heal > 0.3 and not o.done then
			o.done = true
			o.land(BLACK)
		end
		local n = if t > 1.35 then 3 elseif t > 0.7 then 2 elseif t > 0.1 then 1 else 0
		if n > broke then
			broke = n
			FXKit.pulse(mid, rgb(40, 255, 230), 60, 0.35)
			for _ = 1, 4 do
				emit("slip", 3, cf * CF(rng:NextNumber(-14, 14), 0.5, rng:NextNumber(-9, 9)) * ANG(0, 0, math.pi / 2), 1)
			end
		end
		lay(dark, cf * CF(0, -0.6, 0), (30 + 22 * n) * (1 - heal), if n > 0 then 0.9 * (1 - heal) else 0)
		for i, q in panes do
			local since = t - (if i == 1 then 0.1 elseif i == 2 then 0.7 else 1.35)
			local s = if since < 0 then 0 elseif since < 0.05 then 0.55 elseif since < 0.1 then 0.85 else 1 + 0.06 * math.exp(-(since - 0.1) * 12)
			lay(q, cf * CF(0, 0.1 * i, 0) * ANG(0, i * 2.1, 0), (18 + 17 * i) * max(s, 0.01) * (1 - heal), if since > 0 then 1 - heal else 0)
		end
		-- it opens in the middle of the crack, looks at the pen, blinks away
		local see = clamp((t - 1.7) / 0.35, 0, 1) * clamp((3.9 - t) / 0.2, 0, 1)
		gaze(lid, see)
		lay(lid, cf * CF(1.2 * sin(t * 1.7), 0.5, 1.5 * see) * HALF, 27, if see > 0.02 then 1 else 0, 27 * EYE[5] / EYE[4])
	end, function()
		dark.p:Destroy()
		lid.p:Destroy()
		for _, q in panes do
			q.p:Destroy()
		end
	end
end

ARRIVE.Ascended = function(o) -- a star comes out over the pen and opens four wings; the feathers of the lawn go up to it, then it folds them round the pet
	local star, pair, down, hit = quad("vfx_glow", true), lightwings(), take("ray"), false
	for _, d in star.d do
		d.Color3 = rgb(196, 222, 255)
	end
	down.q.Color = cs(WHITE, rgb(170, 208, 255))
	local yaw = math.atan2(-o.face.X, -o.face.Z)
	return 5.8, function(_, t, dt)
		local fall = ease(clamp((t - 4.4) / 0.7, 0, 1))
		local mid = (o.sky + V3(0, 27 + 0.8 * sin(t * 1.6), 0)):Lerp(o.at, fall)
		local gone = clamp((5.2 - t) / 0.2, 0, 1)
		lay(star, CFrame.lookAt(mid, mid + o.face) * ANG(-math.pi / 2, 0, 0) * CF(0, -0.5, 0), (6 + 26 * out(clamp(t / 1.2, 0, 1))) * (1 - 0.8 * fall), 0.8 * min(1, t * 3) * gone)
		for i, q in pair do
			local side, small = if i % 2 == 1 then 1 else -1, i > 2
			local open = out(clamp((t - (if small then 0.95 else 0.45)) / 0.8, 0, 1)) * (1 - 0.9 * fall)
			local roll = -0.4 - (if small then 0.85 else 0) - 0.8 * (1 - open) + 0.13 * sin(t * 2.1 - (if small then 0.7 else 0)) * open
			board(q, mid, yaw, side, roll, 0, (if small then 24 else 36) * (0.12 + 0.88 * open), 0.40, 0.96 * min(1, open * 3) * gone)
		end
		local q = hump(clamp((t - 0.8) / 4, 0, 1), 0.15, 0.85)
		shine(down, mid, o.at, 3, 9, 0.7 * q, 0.35 * q)
		if t > 1.2 and t < 4 and every(o, "t1", 0.3, dt) then
			emit("rise", 3, CF(o.sky + V3(rng:NextNumber(-INSIDE, INSIDE) * 0.8, 0.5, rng:NextNumber(-INSIDE, INSIDE) * 0.8)), 1)
		end
		if t > 5.05 and not hit then
			hit = true
			scatter("glint", 3, o.at, 3, 5, 1.1)
			o.land(nil)
		end
	end, function()
		star.p:Destroy()
		for _, q in pair do
			q.p:Destroy()
		end
		shine(down, o.at, o.at, 0, 0, 0, 0)
		give("ray", down)
	end
end

ARRIVE.Primordial = function(o) -- the sky over the pen turns to black rock; with every beat of a heart the fire in its cracks runs further out. Then a piece of it breaks loose, falls on the pet, and the ground answers in jets of fire
	local dark, veins, rock = quad("vfx_glow", true), cut(ART.veins_sky), bit("CoalC")
	for _, d in dark.d do
		d.Color3 = rgb(14, 5, 4)
	end
	local tail, jets = take("blaze"), {}
	for i = 1, 3 do
		jets[i] = take("hue")
		jets[i].q.Color = cs(rgb(255, 246, 196), rgb(255, 150, 30), rgb(226, 40, 10))
	end
	local BEAT, beats, hit = { 0.2, 1.1, 2.0 }, 0, false
	return 6.2, function(_, t)
		local mid = o.sky + V3(0, 36, 0)
		local cf = CFrame.lookAt(mid, mid + o.face * 2 - Vector3.yAxis) * ANG(-math.pi / 2, 0, 0)
		local n = if t > BEAT[3] then 3 elseif t > BEAT[2] then 2 elseif t > BEAT[1] then 1 else 0
		local since = if n > 0 then t - BEAT[n] else 0
		if n > beats then
			beats = n
			FXKit.pulse(mid, rgb(255, 96, 20), 60, 0.35)
		end
		local heal = ease(clamp((t - 3.4) / 0.6, 0, 1)) -- the sky closes over the hole while its piece falls
		local size = if n == 0 then 0 else (10 + 18 * (n - 1 + out(min(1, since / 0.35)))) * (1 - 0.5 * heal)
		local there = if n > 0 then 1 - heal else 0
		lay(dark, cf * CF(0, -0.6, 0), size * 1.5, 0.94 * there)
		lay(veins, cf * CF(0, 0.2, 0), size, there * (0.5 + 0.5 * math.exp(-since * 2.5)))
		-- the piece: it works its way out from the third beat on, hangs, and falls faster and faster
		local grow, fall = out(clamp((t - 2.0) / 0.9, 0, 1)), clamp((t - 3.4) / 0.6, 0, 1) ^ 2
		local at = (mid + cf.UpVector * (5 * grow)):Lerp(o.at, fall)
		put(rock, CF(at) * ANG(t * 1.7, t * 2.3, 0), 8 * grow * (1 - 0.6 * fall), if t < 4 then min(1, grow * 3) else 0)
		draw(tail, CF(at), 7 * (1 - 0.5 * fall), t > 3.45 and t < 4)
		if t > 4 and not hit then
			hit = true
			FXKit.pulse(o.at, rgb(255, 120, 30), 60, 0.4)
			scatter("cinder", 3, o.at, 3, 5, 1.1)
			emit("maw", 3, CF(keep(o.a, V3(o.at.X, o.sky.Y + 0.1, o.at.Z), 4)), 1)
			o.land(BASALT)
		end
		for i, b in jets do
			local q = hump(clamp((t - 4 - 0.09 * i) / 1.6, 0, 1), 0.10, 0.4)
			local side = V3(-o.face.Z, 0, o.face.X) * (i - 2)
			local p0 = V3(o.at.X, o.sky.Y, o.at.Z) - o.face * 5 + side * 6 -- behind the pet
			shine(b, p0, p0 + (Vector3.yAxis + side * 0.3) * (if i == 2 then 30 else 22) * out(q), 2.2, 7, 0.95 * q, 0, 0.6, 0.8 * q)
		end
	end, function()
		for _, q in { dark, veins, rock } do
			q.p:Destroy()
		end
		draw(tail, PARK, 0, false)
		give("blaze", tail)
		for _, b in jets do
			shine(b, o.at, o.at, 0, 0, 0, 0)
			give("hue", b)
		end
	end
end

local ARRIVE_SFX = { Cosmic = { { 0, "WhooshBig", 0.7 }, { 1.0, "HarpGliss", 0.6 }, { 3.7, "HitMagic", 0.7 } }, Supreme = { { 0.1, "CrystalRing", 0.8 }, { 0.7, "ChoirHit", 0.6 }, { 4.1, "SparkleRise", 0.7 } },
	Secret = { { 0.1, "HitGlass", 0.5 }, { 0.7, "HitGlass", 0.7 }, { 1.35, "HitGlass", 1 }, { 4.0, "TimeStop", 0.5 } },
	Ascended = { { 0.4, "WingUnfurl", 0.8 }, { 0.9, "ChoirSwell", 0.6 }, { 5.0, "SparkleRise", 0.7 } },
	Primordial = { { 0.15, "Heartbeat", 1 }, { 1.05, "Heartbeat", 1 }, { 1.95, "HitCrater", 0.7 }, { 3.4, "WhooshBig", 0.8 }, { 4.0, "HitBoom", 0.9 }, { 4.15, "RockDebris", 0.7 } } }
local start
local list = {}
function TierAura.Arrive(plot, rarity)
	local make = ARRIVE[rarity]
	if not make or FXKit.calm() then
		return
	end
	local pen, who = WorldConfig.PlotCFrame(plot), { k = 1 }
	for _, a in list do
		if a.pen == plot and a.rarity == rarity then
			who = a
		end
	end
	local sky = pen.Position + V3(0, WorldConfig.PLOT_TOP_Y + 0.4, 0)
	local o = { sky = sky, at = sky, face = pen.LookVector, a = who }
	function o.land(kinds) -- it goes into the pet, and the grass at its feet answers (kinds: nil = with feathers)
		if who.pos and who.gy then
			for i = 1, 8 do
				local at = behind(who, if i % 2 == 0 then 1 else -1)
				if kinds then
					sprout(kinds, at, who.k * 1.3)
				else
					emit("rise", who.k * 1.3, CF(at + V3(0, 0.3, 0)), 1)
				end
			end
			who.nextShow = 0
		end
	end
	local ear = part()
	ear.CFrame = CF(sky + V3(0, 14, 0))
	local life, step, done = make(o)
	local cues = table.clone(ARRIVE_SFX[rarity])
	act(who, life, function(u, dt)
		local t = u * life
		if who.pos then
			o.at = who.pos + V3(0, 0.5 * who.h, 0)
		end
		if cues[1] and t >= cues[1][1] then
			local c = table.remove(cues, 1)
			if state and state.PlaySfx then
				state.PlaySfx(c[2], { Volume = c[3], At = ear })
			end
		end
		step(u, t, dt)
	end, function()
		done()
		ear:Destroy()
	end)
	start()
end

-- the pets -----------------------------------------------------------------------------------------------------------

local byModel = {}
local running = false
local down = RaycastParams.new()
down.FilterType = Enum.RaycastFilterType.Exclude

local function drop(a)
	local i = table.find(list, a)
	if i then
		table.remove(list, i)
	end
	byModel[a.model] = nil
	a.dead = true
	for j = #acts, 1, -1 do
		if acts[j].a == a then
			local x = table.remove(acts, j)
			if x.done then
				x.done()
			end
		end
	end
	local def = TIER[a.rarity]
	if def.drop then
		pcall(def.drop, a)
	end
	for key, x in a.it do
		if type(x) == "table" then
			if x.p then
				x.p:Destroy()
			elseif x.q and typeof(x.q) == "Instance" then
				x.q:Destroy()
				x.a:Destroy()
				x.b:Destroy()
			else
				for _, y in x do
					if type(y) == "table" and MAKE[key] then
						draw(y, PARK, 0, false)
						give(key, y)
					elseif type(y) == "table" and y.p then
						y.p:Destroy()
					elseif type(y) == "table" and type(y.q) == "table" then
						y.q.p:Destroy()
					end
				end
			end
		end
	end
end

local function penOf(at)
	for i in WorldConfig.Plots do
		local p = WorldConfig.PlotCFrame(i):PointToObjectSpace(at)
		if math.abs(p.X) < WorldConfig.PLOT_SIZE.X / 2 and math.abs(p.Z) < WorldConfig.PLOT_SIZE.Z / 2 then
			return i
		end
	end
	return nil
end
local frame
function start()
	if not running then
		running = true
		RunService.RenderStepped:Connect(frame)
	end
end

-- a pet of the five rarest tiers that comes after the pens' first pets were built is news to everyone, once
local born, told = os.clock(), {}
local function news(a)
	local key, now = a.pen .. ":" .. tostring(a.model:GetAttribute("SpeciesId")), os.clock()
	if not ARRIVE[a.rarity] or told[key] then
		return
	end
	told[key] = true
	if now - born > 20 and now - (told[a.pen] or 0) > 8 then -- several at once (their owner joined): one sky is enough
		told[a.pen] = now
		TierAura.Arrive(a.pen, a.rarity)
	end
end

local LAMP = 0.5 -- the hub's light blooms far round a pet's own lamps (its Neon parts): this much of a white one is left, 0.85 of a coloured one
function TierAura.Add(model, rarity, o)
	if byModel[model] or not model.PrimaryPart then
		return byModel[model]
	end
	if not TIER[rarity or ""] then
		local def = PetsConfig.Get(tostring(model:GetAttribute("SpeciesId") or ""))
		rarity = model:GetAttribute("TierAura") or (def and def.Rarity) or "Common"
	end
	local root = model.PrimaryPart
	local _, ext = model:GetBoundingBox()
	local body, big = root, 0
	for _, x in model:GetDescendants() do
		if x:IsA("BasePart") and x.Material == Enum.Material.Neon then
			local _, strong = x.Color:ToHSV()
			x.Color = x.Color:Lerp(Color3.new(), 0.15 + (0.85 - LAMP) * (1 - strong))
		end
		if x:IsA("BasePart") and x ~= root and x.Size.X * x.Size.Y * x.Size.Z > big then
			body, big = x, x.Size.X * x.Size.Y * x.Size.Z
		end
	end
	-- how high the body sits over the root at rest, from the asset (the model may already be posed)
	local base = body.Position.Y - root.Position.Y
	local src = ReplicatedStorage:FindFirstChild("Assets")
	src = src and src:FindFirstChild("Pets")
	src = src and src:FindFirstChild(tostring(model:GetAttribute("SpeciesId") or model.Name))
	local b0, r0 = src and src:FindFirstChild(body.Name, true), src and src:FindFirstChild("Root")
	if b0 and r0 and b0:IsA("BasePart") then
		base = r0.CFrame:PointToObjectSpace(b0.Position).Y * body.Size.Y / b0.Size.Y
	end
	local a = { model = model, root = root, po = root.CFrame:ToObjectSpace(model:GetPivot()), rarity = rarity, it = {}, r = max(ext.X, ext.Z) / 2, h = ext.Y,
		l = ext.Z / 2, wide = ext.X / 2, w = min(ext.X, ext.Z) / 2, k = clamp(max(ext.X, ext.Z) / 5, 0.7, 3), seed = rng:NextNumber() * TAU, see = 0, sp = 0, up = 0, alt = 0, rest = 0, went = 0, side = 1, hop = 0, yaw = 0, rank = 99, dist = math.huge,
		body = body, base = base, nextShow = os.clock() + rng:NextNumber(3, 9), floor = o and o.Floor, ray = 0, steps = {}, near = 1, mate = Vector3.zero, turn = 0, bl = ext.Z / 2, rl = ext.Z / 2, rw = ext.X / 2 }
	a.cf = model:GetPivot()
	a.back, a.run = a.cf, a.cf
	a.pos, a.gy = a.cf.Position, a.floor
	local _, yaw = a.cf:ToOrientation()
	a.yaw = yaw
	a.pen = o and o.Pen
	a.yard = a.pen and WorldConfig.PlotCFrame(a.pen)
	local def = TIER[rarity]
	if def.make then
		def.make(a)
	end
	byModel[model] = a
	table.insert(list, a)
	model.Destroying:Once(function()
		drop(a)
	end)
	start()
	if a.pen then
		news(a)
	end
	return a
end

function TierAura.Get(model)
	return byModel[model]
end

function TierAura.Flourish(model)
	local a = byModel[model]
	if a then
		a.nextShow = 0
	end
end

-- standing = the folder of the pens' pets: they stay on their pen's slab
function TierAura.Watch(folder, standing)
	local function add(m)
		if m:IsA("Model") then
			task.defer(function() -- its place and attributes are set by the lines after its parent
				if m.Parent == folder then
					local at = m:GetPivot().Position
					local pen = if standing then penOf(at) else nil
					TierAura.Add(m, nil, { Pen = pen, Floor = if pen then at.Y - 0.05 else nil }) -- pets stand 0.05 over the slab
				end
			end)
		end
	end
	folder.ChildAdded:Connect(add)
	for _, m in folder:GetChildren() do
		add(m)
	end
end

function TierAura.SetState(s)
	state = s
end

local turn, sortAt, showAt = 0, 0, 0
local crowd = {} -- how many auras each pen holds
local cost, frames = 0, 0
local STUDIO = RunService:IsStudio()

function frame(dt)
	local t0 = os.clock()
	local now = t0
	dt = min(dt, 0.1)
	turn += 1
	table.clear(mp)
	table.clear(mc)
	local cam = workspace.CurrentCamera
	local eye, look = cam.CFrame.Position, cam.CFrame.LookVector
	lens = eye
	local calm, near = FXKit.calm(), if FXKit.low() then 1.6 else 1 -- Performance Mode: EVENTS, FADE and OUT at 38, 50 and 72 studs
	if now > sortAt then -- who is near enough for all of it
		sortAt = now + 0.3
		table.sort(list, function(x, y)
			return x.dist < y.dist
		end)
		local n, echo = 0, 0
		table.clear(crowd)
		for _, a in list do
			if a.pen then
				crowd[a.pen] = (crowd[a.pen] or 0) + 1
			end
		end
		for _, a in list do
			a.packed = a.pen ~= nil and crowd[a.pen] > 4
			if a.shows then
				n += 1
				a.rank = n
				a.echo = false
				if a.rarity == "Eternal" and echo < 2 and not calm then
					echo += 1
					a.echo = true
				end
			else
				a.rank = 99
			end
		end
	end
	for i, a in list do
		local root = a.root
		local cf = root.CFrame * a.po
		local p = cf.Position
		local off = p - eye
		local d = off.Magnitude * near
		a.dist = d
		local shows = d < OUT and a.model.Parent ~= nil and off:Dot(look) > -6 and (root.LocalTransparencyModifier < 0.9 or (a.it.out == true))
		a.shows = shows
		if not shows and a.see <= 0 then
			continue
		end
		local full = a.rank <= FULL and d < EVENTS and not calm
		if not full and (turn + i) % 3 ~= 0 then
			continue
		end
		local step = min(now - (a.last or now), 0.25)
		a.last, whose = now, a
		local def = TIER[a.rarity]
		-- how it moves
		local flat = V3(p.X - a.pos.X, 0, p.Z - a.pos.Z)
		local went = flat.Magnitude
		if went > 14 then
			went = 0
		end
		local lift = a.body.Position.Y - root.Position.Y - a.base
		a.cf, a.pos = cf + V3(0, lift, 0), p
		if step > 0 then
			a.sp += (went / step - a.sp) * min(1, step * 9)
		end
		local lv = cf.LookVector
		local yaw = math.atan2(-lv.X, -lv.Z)
		a.yaw += ((yaw - a.yaw + math.pi) % TAU - math.pi) * min(1, step * 10)
		if a.floor then
			a.gy = a.floor
		elseif now > a.ray then -- a pet that flies with a player: is there ground under it
			a.ray = now + 0.12
			local char = Players.LocalPlayer.Character
			down.FilterDescendantsInstances = { host(), a.model.Parent or a.model, char or a.model }
			local hit = a.sp < 60 and workspace:Raycast(p + V3(0, 1, 0), V3(0, -9, 0), down) -- the roofs and rocks a flight brushes past are no ground
			a.gy = if hit then hit.Position.Y else nil
			local own = char and char.PrimaryPart
			local to = if own then (own.Position - p) * V3(1, 0, 1) else Vector3.zero
			a.mate = if to.Magnitude > 0.1 then to.Unit else Vector3.zero
		end
		a.up = if a.gy then p.Y - a.gy + lift else 9
		a.low = a.pen ~= nil or a.gy ~= nil
		-- a giant (2026-12-23, sizes up to 7x) stands farther from the camera and is beside its player all the same: its landings
		-- threw clouds twelve studs wide, and when he turned the camera ran into them and saw nothing but white
		a.by = a.pen == nil and a.low and d < (if a.by then 18 else 15) * max(1, a.r / 3.35)
		a.near += ((if a.by then 0.6 else 1) - a.near) * min(1, step * 5)
		if a.by then
			local g = math.atan2(off.X, off.Z)
			local s, c = sin(g - a.yaw), cos(g - a.yaw)
			a.turn, a.back = g, CF(a.cf.Position) * ANG(0, g, 0)
			a.run = a.back * ANG(0, math.pi / 2, 0)
			a.bl, a.rl = 1 / math.sqrt((s / a.wide) ^ 2 + (c / a.l) ^ 2), 1 / math.sqrt((c / a.wide) ^ 2 + (s / a.l) ^ 2)
			a.rw = a.bl
		else
			a.turn, a.back, a.run, a.bl, a.rl, a.rw = a.yaw, a.cf, a.cf, a.l, a.l, a.wide
		end
		a.alt += (a.up - a.alt) * min(1, step * 0.8) -- the height it keeps: near 0 on foot, some studs for one that hovers
		a.rest += clamp((if a.sp < 0.5 * a.k and math.abs(a.up - a.alt) < 0.6 * a.k then 1 else 0) - a.rest, -step * 3, step * 0.9)
		if a.hold then
			a.hold -= step
			a.rest = 1
			if a.hold <= 0 then
				a.hold = nil
			end
		end
		local seen = if shows then clamp((OUT - d) / (OUT - FADE), 0, 1) else 0
		if a.by then
			seen *= clamp((d - 4.5) / 2, 0, 1) -- a camera this close to the pet would look through its effects
		end
		a.see += clamp(seen - a.see, -step * 3.5, step * 2.5)
		if def.each then
			def.each(a, step, if calm then a.seed else now, full)
		end
		if full then
			if a.gy then
				if a.up > 0.4 * a.k then
					a.hop = max(a.hop, a.up)
				elseif a.up < 0.14 * a.k and a.hop > 0 then
					if a.hop < 5 * a.k and def.land then
						def.land(a, V3(p.X, a.gy + 0.05, p.Z), clamp(a.hop / (1.6 * a.k), 0.2, 1))
					end
					a.hop = 0
				end
				a.went += went
				if (a.up < 0.5 * a.k or a.alt > a.k and a.up < 8) and a.went > max((if a.alt > a.k then 1.7 else 0.95) * a.k, a.sp * 0.17) then
					a.went = 0
					a.side = -a.side
					local side = ANG(0, a.yaw, 0) * V3(a.side * min(0.34 * a.r, 0.6 * a.w), 0, 0)
					local at = V3(p.X + side.X, a.gy + 0.04, p.Z + side.Z)
					table.insert(a.steps, at)
					if #a.steps > 8 then
						table.remove(a.steps, 1)
					end
					if def.foot then
						def.foot(a, at)
					end
				end
			elseif def.fly and a.sp > 2 then
				def.fly(a, cf, step)
			end
			if a.it.wake then
				move(a.it.wake.p, a.cf)
			end
			if now > a.nextShow and now > showAt and a.see > 0.9 and def.show then
				a.nextShow, showAt = now + rng:NextNumber(11, 20), now + 1.4
				def.show(a)
			end
		end
	end
	for i = #acts, 1, -1 do
		local x = acts[i]
		x.t += dt
		if x.t >= x.life or x.a.dead then
			table.remove(acts, i)
			if x.done then
				x.done()
			end
		else
			whose = x.a
			x.step(x.t / x.life, dt)
		end
	end
	stepCrop(dt, now)
	if #mp > 0 then
		workspace:BulkMoveTo(mp, mc, Enum.BulkMoveMode.FireCFrameChanged)
	end
	if STUDIO then
		cost += os.clock() - t0
		frames += 1
		if frames >= 60 then
			Players.LocalPlayer:SetAttribute("QAAuraCostUs", math.round(cost / frames * 1e6))
			Players.LocalPlayer:SetAttribute("QAAuras", #list)
			cost, frames = 0, 0
		end
	end
end

return TierAura
