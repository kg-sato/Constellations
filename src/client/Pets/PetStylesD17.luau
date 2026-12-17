--!nocheck
-- PetStylesD17: the Day 17 species styles (waves 1 and 2, sections 1-12), split out of PetStyles because a
-- script's Source tops out at 200,000 characters. PetStyles calls this with its S table and the helpers below.
return function(env)
	local S = env.S
	local MECH_LOOK = env.MECH_LOOK
	local NR = env.NR
	local OWL_LOOK = env.OWL_LOOK
	local PI = env.PI
	local PI2 = env.PI2
	local RAINBOW = env.RAINBOW
	local V = env.V
	local WHITE = env.WHITE
	local about = env.about
	local arc = env.arc
	local bell = env.bell
	local cs = env.cs
	local pulse = env.pulse
	local rgb = env.rgb
	local seg = env.seg
	local smooth = env.smooth
	local steps = env.steps

	-- Section 1, Day 17 wave 1: PetStyles entries for CloverLadybug, BalloonPiglet, ZephyrDragonfly, SunrisePeacock.
	-- Paste into src/client/Pets/PetStyles.luau (Common = tier 1, Legendary = tier 5, Mythic = tier 6, Secret = tier 13).
	-- Handles driven, all in the sculpts (tools/art/pets11/s1.py):
	--   CloverLadybug Head, EarL/EarR (antennae), WingL/WingR | BalloonPiglet Head, EarL/EarR, WingL/WingR, Tail
	--   ZephyrDragonfly Head, WingL/WingR, Tail, Core (the wind pinwheel, spin) | SunrisePeacock Head, WingL/WingR, FinL/FinR
	--   (the two fan halves take the wing channels, so wingR folds and flares the fan)

	S.CloverLadybug = { -- a buzzy hover with whirring wing bursts and twitching antennae; trick: a lucky loop-the-loop
		tier = 1,
		trick = "lucky loop",
		dur = 1.6,
		burstAt = 0.55,
		idle = function(h: Data, t: number, a: number): CFrame
			local whirr = pulse(t, 2.6, 0.5)
			h.wingR += (0.12 + 0.3 * whirr) * math.sin(t * 38) * a
			h.earR += 0.3 * pulse(t + 0.8, 1.9, 0.25) * a
			h.earP += 0.12 * math.sin(t * 3.1) * a
			h.headP += 0.1 * math.sin(t * 1.7) * a
			return CFrame.new(0, h.h * (0.04 * math.sin(t * 2.4) + 0.03 * whirr) * a, 0) * CFrame.Angles(0, 0, 0.04 * math.sin(t * 1.3) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local e = bell(u)
			local loop = smooth(seg(u, 0.15, 0.85)) * PI2
			h.wingR += 0.5 * math.sin(u * 90) * e
			h.earR += 0.4 * e
			h.headP += 0.2 * e
			return CFrame.new(0, h.h * 0.35 * e, 0) * about(h.h * 0.5, 0, -loop, 0, 0)
		end,
		aura = {
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 1, life = NR(1.1, 1.6), size = 0.26, speed = NR(0.2, 0.6), accel = V(0, 0.3, 0), color = cs(rgb(210, 255, 160), rgb(120, 230, 70)) },
		},
		burst = {
			{ tex = "vfx_petal", alt = "vfx_spark", amount = 6, life = NR(0.9, 1.4), size = 0.32, speed = NR(2, 4), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(rgb(150, 240, 90), rgb(90, 200, 60)), light = 0.4 },
			{ tex = "vfx_star4", amount = 5, life = NR(0.4, 0.7), size = 0.35, speed = NR(3, 5), drag = 4, color = cs(WHITE, rgb(232, 58, 52)) },
		},
	}

	S.BalloonPiglet = { -- bobbing under its balloons with a lazy pendulum sway, flopping ears, a curly wag and tiny wing flutters; trick: a balloon bounce
		tier = 5,
		trick = "balloon bounce",
		dur = 2.2,
		burstAt = 0.45,
		idle = function(h: Data, t: number, a: number): CFrame
			local flutter = pulse(t + 0.6, 3.2, 0.7)
			h.wingR += (0.1 + 0.35 * flutter) * math.sin(t * 30) * a
			h.tailY += 0.35 * math.sin(t * 7) * a
			h.earR += 0.2 * math.sin(t * 1.9) * a
			h.headP += 0.1 * math.sin(t * 1.1) * a
			h.headR += 0.15 * pulse(t + 2, 4.5, 1.2) * a
			-- the pig hangs from the balloon knot, so it swings about a point high over its back
			return CFrame.new(0, h.h * 0.05 * math.sin(t * 1.3) * a, 0) * about(h.h * 0.9, 0, 0.04 * math.sin(t * 0.9) * a, 0, 0.06 * math.sin(t * 1.3 + 0.5) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local dip = bell(seg(u, 0, 0.25))
			local up = arc(seg(u, 0.2, 0.95))
			local e = bell(u)
			h.wingR += 0.6 * math.sin(u * 80) * e
			h.tailY += 0.6 * math.sin(u * 50) * e
			h.earR += 0.5 * up - 0.3 * dip
			h.headP += 0.3 * up
			return CFrame.new(0, h.h * (0.5 * up - 0.08 * dip), 0) * CFrame.Angles(0, smooth(seg(u, 0.25, 0.85)) * PI2, 0.12 * math.sin(u * PI * 4) * e)
		end,
		aura = {
			{ tex = "vfx_heart", alt = "vfx_glow", amount = 0.35, life = NR(1.6, 2.2), size = 0.3, speed = NR(0.2, 0.4), accel = V(0, 0.4, 0), spin = NR(-20, 20), color = cs(rgb(255, 190, 210), rgb(255, 140, 180)), light = 0.5 },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.65, life = NR(1, 1.5), size = 0.28, speed = NR(0.2, 0.5), accel = V(0, 0.3, 0), color = cs(WHITE, rgb(90, 200, 255)) },
		},
		burst = {
			{ tex = "vfx_ring", amount = 1, life = NR(0.6, 0.6), size = 1.6, grow = 3, flat = true, at = "feet", color = cs(rgb(255, 200, 220)), alpha = 0.2 },
			{ tex = "vfx_heart", alt = "vfx_spark", amount = 10, life = NR(0.8, 1.2), size = 0.4, speed = NR(3, 6), drag = 3, accel = V(0, 1, 0), spin = NR(-60, 60), color = cs(rgb(255, 170, 196), rgb(255, 110, 160)), light = 0.5 },
			{ tex = "vfx_star4", amount = 12, life = NR(0.5, 0.9), size = 0.4, speed = NR(4, 8), drag = 4, color = RAINBOW },
		},
	}

	S.ZephyrDragonfly = { -- a buzzing hover broken by sudden darts, the tail swishing and the wind pinwheel always turning; trick: a whirlwind corkscrew
		tier = 6,
		trick = "whirlwind",
		dur = 2,
		burstAt = 0.4,
		idle = function(h: Data, t: number, a: number): CFrame
			local dart = steps(t, 1.9, { 0, 0.16, 0.16, -0.12, 0.04 }, 0.12)
			h.wingR += 0.18 * math.sin(t * 45) * a
			h.tailY += 0.25 * math.sin(t * 1.6) * a
			h.tailP += 0.1 * math.sin(t * 2.3) * a
			h.headY += 0.3 * dart * a
			h.spin += (2.5 * t) % PI2
			return CFrame.new(h.h * dart * a, h.h * 0.04 * math.sin(t * 2.1) * a, 0) * CFrame.Angles(0, 0, -0.6 * dart * a)
		end,
		play = function(h: Data, u: number): CFrame
			local e = bell(u)
			local turn = smooth(seg(u, 0.05, 0.9)) * PI2 * 2
			h.wingR += 0.5 * math.sin(u * 120) * e
			h.tailY += 0.5 * math.sin(u * PI * 6) * e
			h.spin += 20 * e
			return CFrame.new(h.h * 0.25 * math.sin(turn) * e, h.h * 0.55 * arc(u), h.h * 0.25 * math.cos(turn) * e) * CFrame.Angles(0, turn, 0.3 * e)
		end,
		aura = {
			{ tex = "vfx_wisp", alt = "vfx_glow", amount = 0.4, life = NR(1, 1.6), size = 0.5, grow = 1.5, speed = NR(0.4, 0.9), spin = NR(-90, 90), color = cs(rgb(215, 250, 255), rgb(60, 215, 170)), alpha = 0.45 },
			{ tex = "vfx_spark", amount = 0.6, life = NR(0.5, 0.8), size = 0.22, speed = NR(0.3, 0.8), color = cs(WHITE, rgb(255, 235, 120)) },
		},
		burst = {
			{ tex = "vfx_vortex", alt = "vfx_ring", amount = 1, life = NR(0.8, 0.8), size = 2.2, grow = 2.5, flat = true, spin = NR(240, 300), at = "feet", color = cs(rgb(215, 250, 255), rgb(60, 215, 170)), alpha = 0.2 },
			{ tex = "vfx_wisp", alt = "vfx_glow", amount = 8, life = NR(0.6, 1), size = 0.8, grow = 1.6, speed = NR(3, 6), drag = 3, spin = NR(-200, 200), color = cs(WHITE, rgb(60, 215, 170)), alpha = 0.35 },
			{ tex = "vfx_star4", amount = 14, life = NR(0.5, 0.9), size = 0.4, speed = NR(5, 9), drag = 4, color = cs(WHITE, rgb(255, 235, 120)) },
		},
	}

	S.SunrisePeacock = { -- proud pigeon-step head bobs, the sunrise fan breathing open and shut with a rattle now and then; trick: the sunrise display
		tier = 13,
		trick = "sunrise display",
		dur = 2.6,
		burstAt = 0.4,
		idle = function(h: Data, t: number, a: number): CFrame
			local rattle = pulse(t + 1.5, 5.5, 0.9)
			h.headP += 0.22 * pulse(t, 1.4, 0.35) * a
			h.headY += 0.2 * math.sin(t * 0.45) * a
			h.wingR += (0.06 * math.sin(t * 0.8) + 0.05 * math.sin(t * 55) * rattle) * a
			return CFrame.new(0, 0, h.len * 0.02 * pulse(t, 1.4, 0.35) * a) * CFrame.Angles(0, 0.06 * math.sin(t * 0.45) * a, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local fold = bell(seg(u, 0, 0.3))
			local flare = smooth(seg(u, 0.28, 0.4)) * (1 - smooth(seg(u, 0.85, 1)))
			local shake = 0.06 * math.sin(u * 160) * flare
			h.wingR += 0.45 * fold - 0.2 * flare + shake
			h.headP += 0.3 * flare - 0.2 * fold
			return CFrame.new(0, h.h * 0.06 * arc(seg(u, 0.25, 0.45)), 0) * CFrame.Angles(0, smooth(seg(u, 0.4, 0.9)) * PI2, shake * 0.3)
		end,
		aura = {
			{ tex = "vfx_glow", amount = 0.3, life = NR(1.6, 2.4), size = 0.9, grow = 1.6, speed = NR(0.1, 0.3), color = cs(rgb(255, 220, 120), rgb(255, 170, 60)), alpha = 0.6 },
			{ tex = "vfx_feather", alt = "vfx_spark", amount = 0.3, life = NR(1.8, 2.6), size = 0.32, speed = NR(0.2, 0.4), accel = V(0, -0.4, 0), spin = NR(-90, 90), color = cs(rgb(255, 230, 150), rgb(255, 196, 70)), light = 0.5 },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.6, life = NR(1, 1.5), size = 0.3, speed = NR(0.2, 0.5), accel = V(0, 0.3, 0), color = cs(WHITE, rgb(60, 215, 230)) },
		},
		burst = {
			{ tex = "vfx_burst_fb", alt = "vfx_glow", book = "once", amount = 1, life = NR(0.6, 0.8), size = 2.4, grow = 1.5, color = cs(rgb(255, 240, 170), rgb(255, 170, 50)), alpha = 0.15 },
			{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.55, 0.55), size = 2, grow = 4, flat = true, at = "feet", color = cs(rgb(255, 220, 130)), alpha = 0.15 },
			{ tex = "vfx_feather", alt = "vfx_streak", amount = 14, life = NR(0.9, 1.4), size = 0.45, speed = NR(4, 7), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(rgb(255, 230, 140), rgb(255, 180, 50)), light = 0.5 },
			{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 14, life = NR(0.6, 1), size = 0.4, speed = NR(3, 6), drag = 3, color = cs(WHITE, rgb(60, 215, 230)) },
		},
	}

	-- Section 2, Day 17 wave 1: PetStyles entries for GumdropFrog, SherbetMacaw, KaleidoChameleon, SpectrumGlider.
	-- Paste into src/client/Pets/PetStyles.luau (Common = tier 1, Epic = tier 4, Mythic = tier 6, Secret = tier 13).
	-- Handles driven, all in the sculpts (tools/art/pets11/s2.py):
	--   GumdropFrog Head | SherbetMacaw Head, WingL/WingR, Tail | KaleidoChameleon Head, Tail
	--   SpectrumGlider Head, EarL/EarR, WingL/WingR (the stained-glass membranes), Tail, Halo (spin)

	S.GumdropFrog = { -- squat breathing with head tilts and a little hop now and then; trick: a gumdrop flip
		tier = 1,
		trick = "gumdrop flip",
		dur = 1.4,
		burstAt = 0.6,
		idle = function(h: Data, t: number, a: number): CFrame
			local hop = pulse(t + 0.7, 3.4, 0.32)
			h.headR += 0.2 * pulse(t + 2.1, 4.1, 0.9) * a
			h.headP += 0.08 * math.sin(t * 2.6) * a + 0.2 * hop * a
			return CFrame.new(0, h.h * (0.12 * hop + 0.012 * math.sin(t * 2.6)) * a, 0) * CFrame.Angles(-0.12 * hop * a, 0, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local crouch = bell(seg(u, 0, 0.2))
			local flip = smooth(seg(u, 0.2, 0.85)) * PI2
			h.headP += 0.3 * bell(seg(u, 0.2, 0.9)) - 0.2 * crouch
			return CFrame.new(0, h.h * (0.45 * arc(seg(u, 0.18, 0.88)) - 0.06 * crouch), 0) * about(h.h * 0.5, 0, -flip, 0, 0)
		end,
		aura = {
			{ tex = "vfx_spark", amount = 1, life = NR(0.8, 1.2), size = 0.22, speed = NR(0.2, 0.5), accel = V(0, 0.3, 0), color = cs(rgb(255, 240, 130), rgb(255, 170, 210)) },
		},
		burst = {
			{ tex = "vfx_bubble", alt = "vfx_glow", amount = 6, life = NR(0.7, 1.1), size = 0.35, grow = 1.3, speed = NR(2, 4), drag = 3, accel = V(0, 1, 0), color = cs(rgb(130, 240, 190), rgb(255, 170, 210)), alpha = 0.3 },
			{ tex = "vfx_star4", amount = 5, life = NR(0.4, 0.7), size = 0.35, speed = NR(3, 5), drag = 4, color = cs(WHITE, rgb(255, 240, 130)) },
		},
	}

	S.SherbetMacaw = { -- parrot head-bob grooves and curious held tilts, a swishing tail and wing shuffles; trick: a sherbet dance
		tier = 4,
		trick = "sherbet dance",
		dur = 2.2,
		burstAt = 0.75,
		idle = function(h: Data, t: number, a: number): CFrame
			local groove = pulse(t, 0.55, 0.3) * pulse(t, 6, 3) -- bobs to a beat for three seconds out of six
			h.headP -= 0.35 * groove * a
			h.headR += steps(t + 3, 3, { 0, 0.3, 0, -0.25 }, 0.2) * a
			h.tailY += 0.2 * math.sin(t * 1.8) * a
			h.wingR += 0.18 * pulse(t + 1.2, 4.3, 0.5) * a
			return CFrame.new(0, -h.h * 0.03 * groove * a, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local beat = math.abs(math.sin(u * PI * 8))
			local step = math.sin(u * PI * 4)
			local e = bell(u)
			local spin = smooth(seg(u, 0.7, 0.95)) * PI2
			h.headP -= 0.4 * beat * e
			h.wingR += (0.3 + 0.3 * beat) * e
			h.tailY += 0.4 * step * e
			return CFrame.new(h.h * 0.12 * step * e, h.h * 0.05 * beat * e, 0) * CFrame.Angles(0, spin, -0.1 * step * e)
		end,
		aura = {
			{ tex = "vfx_feather", alt = "vfx_spark", amount = 0.35, life = NR(1.6, 2.2), size = 0.3, speed = NR(0.2, 0.5), accel = V(0, -0.5, 0), spin = NR(-90, 90), color = cs(rgb(255, 214, 70), rgb(70, 190, 255)), light = 0.5 },
			{ tex = "vfx_snowflake", alt = "vfx_star4", amount = 0.5, life = NR(1, 1.5), size = 0.22, speed = NR(0.2, 0.5), accel = V(0, 0.2, 0), spin = NR(-60, 60), color = cs(rgb(255, 220, 235), rgb(190, 235, 255)) },
		},
		burst = {
			{ tex = "vfx_feather", alt = "vfx_streak", amount = 10, life = NR(0.9, 1.4), size = 0.4, speed = NR(3, 6), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(rgb(255, 96, 84), rgb(70, 190, 255)), light = 0.5 },
			{ tex = "vfx_snowflake", alt = "vfx_star4", amount = 8, life = NR(0.6, 1), size = 0.35, speed = NR(3, 6), drag = 4, spin = NR(-120, 120), color = cs(WHITE, rgb(255, 190, 220)) },
			{ tex = "vfx_star4", amount = 8, life = NR(0.5, 0.8), size = 0.4, speed = NR(3, 6), drag = 4, color = cs(WHITE, rgb(255, 214, 70)) },
		},
	}

	S.KaleidoChameleon = { -- the leaf-in-the-wind rock, slow head turns that hold, a coiling tail; trick: a kaleidoscope colour flash
		tier = 6,
		trick = "kaleidoscope",
		dur = 2,
		burstAt = 0.45,
		idle = function(h: Data, t: number, a: number): CFrame
			local rock = math.sin(t * 1.6)
			h.headY += steps(t, 2.8, { 0, 0.45, 0.45, -0.35, 0 }, 0.6) * a
			h.headR += 0.12 * math.sin(t * 0.7) * a
			h.tailP += 0.25 * math.sin(t * 0.9) * a
			h.tailY += 0.12 * math.sin(t * 0.6) * a
			return CFrame.new(0, 0, h.len * 0.03 * rock * a) * about(0, 0, 0.02 * rock * a, 0, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local puff = smooth(seg(u, 0.1, 0.4)) * (1 - smooth(seg(u, 0.8, 1)))
			local shake = 0.05 * math.sin(u * 140) * puff
			h.headP += 0.3 * puff
			h.headY += 0.2 * math.sin(u * PI * 4) * puff
			h.tailP += 0.5 * puff
			h.tailY += shake * 3
			return CFrame.new(0, h.h * 0.08 * puff, 0) * CFrame.Angles(0, shake, shake)
		end,
		aura = {
			{ tex = "vfx_shard", alt = "vfx_star4", amount = 0.45, life = NR(1.2, 1.8), size = 0.28, speed = NR(0.2, 0.5), accel = V(0, 0.4, 0), spin = NR(-90, 90), color = cs(rgb(70, 200, 235), rgb(255, 226, 90)) },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.6, life = NR(1, 1.6), size = 0.3, speed = NR(0.2, 0.5), accel = V(0, 0.3, 0), color = RAINBOW },
		},
		burst = {
			{ tex = "vfx_ring", amount = 1, life = NR(0.7, 0.7), size = 2, grow = 3, flat = true, at = "feet", color = RAINBOW, alpha = 0.2 },
			{ tex = "vfx_shard", alt = "vfx_star4", amount = 16, life = NR(0.6, 1), size = 0.4, speed = NR(4, 8), drag = 4, spin = NR(-200, 200), color = RAINBOW },
			{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 10, life = NR(0.6, 1), size = 0.4, speed = NR(1, 3), color = RAINBOW },
		},
	}

	S.SpectrumGlider = { -- membranes held wide in a slow banking glide-sway, ear twitches, a rippling ribbon tail, the star halo turning; trick: a spectrum glide
		tier = 13,
		trick = "spectrum glide",
		dur = 2.6,
		burstAt = 0.3,
		idle = function(h: Data, t: number, a: number): CFrame
			local bank = math.sin(t * 0.8)
			h.wingR += (0.1 * math.sin(t * 1.6) - 0.1 * bank) * a
			h.earR += 0.3 * pulse(t + 0.4, 2.7, 0.22) * a
			h.tailY += 0.3 * math.sin(t * 2.2) * a
			h.tailP += 0.15 * math.sin(t * 1.4 + 1) * a
			h.headR += 0.1 * bank * a
			h.spin += (0.9 * t) % PI2
			return CFrame.new(0, h.h * 0.02 * math.sin(t * 1.6) * a, 0) * about(h.h * 0.4, 0, 0, 0, 0.05 * bank * a)
		end,
		play = function(h: Data, u: number): CFrame
			local crouch = bell(seg(u, 0, 0.18))
			local air = seg(u, 0.15, 0.95)
			local glide = bell(air)
			local turn = smooth(air) * PI2
			h.wingR += 0.5 * glide - 0.25 * crouch
			h.tailP += 0.4 * glide
			h.earR += 0.4 * glide
			h.spin += 12 * glide
			return CFrame.new(h.h * 0.3 * math.sin(turn) * glide, h.h * (0.6 * arc(air) - 0.06 * crouch), h.h * 0.3 * (1 - math.cos(turn)) * glide)
				* CFrame.Angles(0, turn, -0.35 * glide)
		end,
		aura = {
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.7, life = NR(1, 1.6), size = 0.3, speed = NR(0.2, 0.5), accel = V(0, 0.3, 0), color = cs(rgb(255, 120, 200), rgb(110, 230, 255)) },
			{ tex = "vfx_wisp", alt = "vfx_glow", amount = 0.3, life = NR(1.4, 2), size = 0.5, grow = 1.4, speed = NR(0.2, 0.4), spin = NR(-60, 60), color = cs(rgb(255, 160, 220), rgb(150, 230, 255)), alpha = 0.5 },
			{ tex = "vfx_star4", amount = 0.4, life = NR(0.8, 1.2), size = 0.26, speed = NR(0.1, 0.3), at = "head", color = cs(WHITE, rgb(255, 220, 110)) },
		},
		burst = {
			{ tex = "vfx_ring", amount = 1, life = NR(0.8, 0.8), size = 2.2, grow = 3, flat = true, at = "feet", color = cs(rgb(255, 120, 200), rgb(110, 230, 255)), alpha = 0.2 },
			{ tex = "vfx_nebula", alt = "vfx_glow", amount = 4, life = NR(0.9, 1.3), size = 1.2, grow = 1.6, speed = NR(1, 2), color = cs(rgb(190, 170, 255), rgb(255, 120, 200)), alpha = 0.45 },
			{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 16, life = NR(0.6, 1), size = 0.4, speed = NR(2, 4), drag = 2, accel = V(0, 2, 0), color = RAINBOW },
			{ tex = "vfx_star4", amount = 14, life = NR(0.6, 1), size = 0.45, speed = NR(5, 9), drag = 4, color = cs(WHITE, rgb(110, 230, 255)) },
		},
	}

	-- Section 3, Day 17 wave 1: PetStyles entries for StaticHedgehog, CoilSnail, TempestRhino, TeslaEel.
	-- Paste into src/client/Pets/PetStyles.luau (Common = tier 1, Legendary = tier 5, Secret = tier 13). Handles driven,
	-- all in the sculpts:
	--   StaticHedgehog Head | CoilSnail Head, EarL/EarR (eye stalks), Tail | TempestRhino Head, EarL/EarR, Tail
	--   TeslaEel Head, Tail (Tail2 and Tail3 hang off it and follow), FinL/FinR
	-- Not driven (no ROLE entry): TempestRhino Cloud (its own "float" motion), TeslaEel Tail2/Tail3 (their "swish" lags).

	S.StaticHedgehog = { -- quick sniffing nods and a static shiver that runs through its quills; trick: curls into a ball and rolls a spark hop
		tier = 1,
		trick = "static roll",
		dur = 1.4,
		burstAt = 0.55,
		idle = function(h: Data, t: number, a: number): CFrame
			local sniff = pulse(t, 2.1, 0.18) + pulse(t - 0.26, 2.1, 0.18)
			local shiver = pulse(t + 0.7, 4.3, 0.35)
			h.headP += 0.18 * sniff * a
			h.headY += 0.2 * math.sin(t * 0.7) * a
			return CFrame.new(0, h.h * 0.02 * shiver * a, 0) * CFrame.Angles(0, 0, 0.05 * math.sin(t * 60) * shiver * a)
		end,
		play = function(h: Data, u: number): CFrame
			local curl = bell(seg(u, 0, 0.9))
			h.headP -= 0.6 * curl
			return CFrame.new(0, h.h * (0.3 * arc(seg(u, 0.2, 0.85)) - 0.05 * bell(seg(u, 0, 0.2))), 0)
				* about(h.h * 0.45, 0, -smooth(seg(u, 0.2, 0.85)) * PI2, 0, 0)
		end,
		aura = {
			{ tex = "vfx_spark", amount = 1, life = NR(0.3, 0.5), size = 0.2, speed = NR(0.2, 0.6), color = cs(WHITE, rgb(255, 230, 40)) },
		},
		burst = {
			{ tex = "vfx_lightning_fb", alt = "vfx_spark", book = "random", amount = 6, life = NR(0.2, 0.35), size = 0.5, speed = NR(1, 3), color = cs(WHITE, rgb(255, 230, 40)) },
			{ tex = "vfx_star4", amount = 5, life = NR(0.4, 0.7), size = 0.3, speed = NR(3, 5), drag = 4, color = cs(WHITE, rgb(255, 230, 40)) },
		},
	}

	S.CoilSnail = { -- slow sliding squish with eye stalks that twitch and peek; trick: pulls its stalks in and fires the coil
		tier = 1,
		trick = "coil zap",
		dur = 1.6,
		burstAt = 0.6,
		idle = function(h: Data, t: number, a: number): CFrame
			local peek = pulse(t, 3.4, 0.5)
			h.earR += (0.25 * math.sin(t * 1.3) + 0.3 * pulse(t + 1.2, 2.7, 0.2)) * a
			h.earP -= 0.25 * peek * a
			h.headY += 0.15 * math.sin(t * 0.6) * a
			h.tailY += 0.15 * math.sin(t * 1.1) * a
			return CFrame.new(0, 0, h.len * 0.02 * math.sin(t * 0.9) * a) * CFrame.Angles(0, 0.04 * math.sin(t * 0.6) * a, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local tuck = bell(seg(u, 0, 0.6))
			local zap = bell(seg(u, 0.55, 0.8))
			h.earP += 0.9 * tuck
			h.headP -= 0.3 * tuck
			h.tailP += 0.3 * zap
			return CFrame.new(0, -h.h * 0.04 * tuck + h.h * 0.08 * zap, 0) * CFrame.Angles(0, 0, 0.06 * math.sin(u * 70) * zap)
		end,
		aura = {
			{ tex = "vfx_spark", amount = 1, life = NR(0.3, 0.5), size = 0.2, speed = NR(0.3, 0.8), accel = V(0, 0.8, 0), at = "head", color = cs(WHITE, rgb(60, 230, 255)) },
		},
		burst = {
			{ tex = "vfx_lightning_fb", alt = "vfx_spark", book = "random", amount = 6, life = NR(0.2, 0.35), size = 0.55, speed = NR(1, 3), color = cs(WHITE, rgb(60, 230, 255)) },
			{ tex = "vfx_ring", amount = 1, life = NR(0.4, 0.4), size = 1, grow = 3, flat = true, at = "feet", color = cs(rgb(60, 230, 255)), alpha = 0.3 },
		},
	}

	S.TempestRhino = { -- a heavy storm-cloud stance: big breaths, slow head swings, ear flicks and a rain-swishing tail; trick: a thunder charge that ends in a horn strike
		tier = 5,
		trick = "thunder charge",
		dur = 2.2,
		burstAt = 0.62,
		idle = function(h: Data, t: number, a: number): CFrame
			h.headY += 0.22 * math.sin(t * 0.45) * a
			h.headP -= 0.1 * pulse(t, 4.2, 0.6) * a
			h.earR += 0.35 * pulse(t + 0.8, 2.9, 0.15) * a
			h.tailY += 0.35 * math.sin(t * 2.4) * a
			return about(0, h.len * 0.3, 0.02 * (math.sin(t * 0.6) * 0.5 + 0.5) * a, 0, 0.015 * math.sin(t * 0.8) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local paw = bell(seg(u, 0, 0.3))
			local charge = smooth(seg(u, 0.25, 0.55)) * (1 - smooth(seg(u, 0.75, 1)))
			local strike = bell(seg(u, 0.55, 0.75))
			h.headP -= 0.35 * paw + 0.3 * charge
			h.headP += 0.6 * strike
			h.earR -= 0.4 * charge
			h.tailP += 0.5 * charge
			return CFrame.new(0, h.h * 0.06 * strike, -h.len * 0.25 * charge)
				* about(0, h.len * 0.3, 0.05 * math.sin(u * 50) * paw - 0.12 * strike, 0, 0.03 * math.sin(u * 80) * charge)
		end,
		aura = {
			{ tex = "vfx_raindrop", alt = "vfx_streak", amount = 0.55, life = NR(0.5, 0.8), size = 0.35, speed = NR(4, 6), spread = Vector2.new(10, 10), accel = V(0, -6, 0), color = cs(rgb(200, 240, 255), rgb(120, 190, 230)), alpha = 0.35 },
			{ tex = "vfx_lightning_fb", alt = "vfx_spark", book = "random", amount = 0.45, life = NR(0.2, 0.35), size = 0.5, at = "head", color = cs(WHITE, rgb(70, 230, 255)) },
		},
		burst = {
			{ tex = "vfx_lightning_fb", alt = "vfx_spark", book = "random", amount = 10, life = NR(0.25, 0.45), size = 0.9, speed = NR(2, 4), at = "head", color = cs(WHITE, rgb(70, 230, 255)) },
			{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.55, 0.55), size = 2, grow = 4, flat = true, at = "feet", color = cs(rgb(150, 220, 255)), alpha = 0.15 },
			{ tex = "vfx_dust", alt = "vfx_glow", amount = 6, life = NR(0.6, 1), size = 0.8, grow = 1.6, speed = NR(1, 2), drag = 2, at = "feet", color = cs(rgb(200, 206, 230), rgb(120, 130, 162)), alpha = 0.4, light = 0 },
		},
	}

	S.TeslaEel = { -- a slow air-swim: the body weaves, the chained tail ripples behind, fins paddle and sparks crawl its rings; trick: a rising tesla spiral that discharges
		tier = 13,
		trick = "tesla spiral",
		dur = 2.6,
		burstAt = 0.72,
		idle = function(h: Data, t: number, a: number): CFrame
			local w = t * 1.3
			h.tailY += 0.4 * math.sin(w + 1.4) * a
			h.tailP += 0.12 * math.sin(t * 0.7) * a
			h.headY -= 0.14 * math.sin(w) * a
			h.headP += 0.06 * math.sin(t * 0.9) * a
			h.wingR += 0.3 * math.sin(t * 2.6) * a
			h.jaw += 0.1 * pulse(t, 5.1, 0.5) * a
			return CFrame.new(h.h * 0.08 * math.sin(w - 1) * a, h.h * 0.08 * math.sin(t * 0.8) * a, 0)
				* about(h.h * 0.5, 0, 0.04 * math.sin(t * 0.8) * a, 0.16 * math.sin(w) * a, -0.06 * math.sin(w) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local e = bell(u)
			local up = smooth(seg(u, 0, 0.65)) * (1 - smooth(seg(u, 0.8, 1)))
			local zap = bell(seg(u, 0.65, 0.85))
			h.tailY += 0.6 * math.sin(u * 16) * e
			h.wingR += 0.8 * e
			h.headP += 0.3 * zap
			return CFrame.new(0, h.h * 0.7 * up, 0)
				* about(h.h * 0.5, 0, 0.2 * zap, smooth(seg(u, 0.05, 0.75)) * PI2, 0.45 * bell(seg(u, 0.05, 0.75)) + 0.05 * math.sin(u * 90) * zap)
		end,
		aura = {
			{ tex = "vfx_lightning_fb", alt = "vfx_spark", book = "random", amount = 0.4, life = NR(0.2, 0.35), size = 0.55, color = cs(WHITE, rgb(90, 240, 255)) },
			{ tex = "vfx_spark", amount = 0.4, life = NR(0.4, 0.7), size = 0.24, speed = NR(0.2, 0.6), color = cs(rgb(255, 240, 120), rgb(90, 240, 255)) },
			{ tex = "vfx_wisp", alt = "vfx_spark", amount = 0.2, life = NR(1.2, 1.8), size = 0.6, grow = 0.6, speed = NR(0.4, 0.8), spread = Vector2.new(40, 40), color = cs(rgb(150, 158, 188), rgb(90, 240, 255)), alpha = 0.4 },
		},
		burst = {
			{ tex = "vfx_vortex", alt = "vfx_ring", amount = 1, life = NR(0.9, 0.9), size = 2.5, grow = 3, flat = true, spin = NR(180, 240), at = "feet", color = cs(rgb(90, 240, 255), rgb(255, 232, 70)), alpha = 0.15 },
			{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.6, 0.6), size = 2.5, grow = 5, color = cs(rgb(90, 240, 255)), alpha = 0.15 },
			{ tex = "vfx_lightning_fb", alt = "vfx_spark", book = "random", amount = 14, life = NR(0.25, 0.45), size = 1, speed = NR(3, 6), color = cs(WHITE, rgb(90, 240, 255)) },
			{ tex = "vfx_star4", amount = 12, life = NR(0.5, 0.9), size = 0.45, speed = NR(5, 9), drag = 3, color = cs(WHITE, rgb(255, 232, 70)) },
		},
	}

	-- Section 4, Day 17 wave 1: PetStyles entries for RadarBat, CometTadpole, PlanetOtter, VoyagerAlbatross.
	-- Paste into src/client/Pets/PetStyles.luau (Common = tier 1, Legendary = tier 5, Secret = tier 13). Handles driven,
	-- all in the sculpts:
	--   RadarBat Head, EarL/EarR (the dishes), WingL/WingR | CometTadpole Tail (it has no Head: the face is on Body)
	--   PlanetOtter Head, ArmL/ArmR, Tail, Ring (the planet) | VoyagerAlbatross Head, WingL/WingR, Tail (the sensor boom)

	local BAT_SCAN = { 0, 0.6, 0.6, -0.5, -0.5, 0 }
	local ALB_LOOK = { 0, 0.6, 0, -0.6 }

	S.RadarBat = { -- a hovering flutter while both dish ears scan, hold and swing back; trick: a happy radar ping with a twirl
		tier = 1,
		trick = "radar ping",
		dur = 1.5,
		burstAt = 0.5,
		idle = function(h: Data, t: number, a: number): CFrame
			local scan = steps(t, 1.1, BAT_SCAN, 0.2)
			h.earR += 0.25 * scan * a
			h.earP += 0.2 * steps(t + 0.55, 1.1, BAT_SCAN, 0.2) * a
			h.headR += 0.12 * scan * a
			h.wingR += (0.3 * math.sin(t * 9) + 0.2) * a
			return CFrame.new(0, h.h * 0.04 * math.sin(t * 2.2) * a, 0) * CFrame.Angles(0, 0, 0.04 * math.sin(t * 1.1) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local e = bell(u)
			local ping = bell(seg(u, 0.4, 0.6))
			h.earR -= 0.5 * ping
			h.earP -= 0.3 * ping
			h.headP += 0.25 * ping
			h.wingR += (0.6 + 0.4 * math.sin(u * 60)) * e
			return CFrame.new(0, h.h * 0.25 * arc(seg(u, 0.1, 0.9)), 0) * CFrame.Angles(0, smooth(seg(u, 0.15, 0.85)) * PI2, 0)
		end,
		aura = {
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 1, life = NR(1, 1.5), size = 0.24, speed = NR(0.2, 0.5), at = "head", color = cs(WHITE, rgb(60, 230, 255)) },
		},
		burst = {
			{ tex = "vfx_ring", amount = 2, life = NR(0.5, 0.7), size = 0.8, grow = 4, at = "head", color = cs(rgb(60, 230, 255)), alpha = 0.3 },
			{ tex = "vfx_star4", amount = 5, life = NR(0.4, 0.7), size = 0.3, speed = NR(3, 5), drag = 4, color = cs(WHITE, rgb(176, 160, 255)) },
		},
	}

	S.CometTadpole = { -- a wiggly hover with a fast tail beat and little darts forward; trick: a comet dash loop
		tier = 1,
		trick = "comet loop",
		dur = 1.5,
		burstAt = 0.2,
		idle = function(h: Data, t: number, a: number): CFrame
			local dart = pulse(t, 2.8, 0.4)
			h.tailY += (0.35 + 0.25 * dart) * math.sin(t * (8 + 6 * dart)) * a
			h.tailP += 0.1 * math.sin(t * 1.3) * a
			return CFrame.new(0, h.h * 0.08 * math.sin(t * 1.6) * a, -h.len * 0.06 * dart * a)
				* CFrame.Angles(0.05 * math.sin(t * 1.6 + 1) * a, 0.1 * math.sin(t * 0.7) * a, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local e = bell(u)
			local loop = smooth(seg(u, 0.1, 0.9)) * PI2
			h.tailY += 0.6 * math.sin(u * 50) * e
			return CFrame.new(0, h.h * 0.5 * (1 - math.cos(loop)) * 0.5, -h.len * 0.25 * math.sin(loop))
				* about(h.h * 0.5, 0, -loop, 0, 0)
		end,
		aura = {
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 1, life = NR(0.9, 1.4), size = 0.24, speed = NR(0.1, 0.4), color = cs(rgb(255, 250, 210), rgb(255, 226, 90)) },
		},
		burst = {
			{ tex = "vfx_wisp", alt = "vfx_streak", amount = 4, life = NR(0.5, 0.8), size = 0.5, speed = NR(3, 5), drag = 4, color = cs(rgb(255, 240, 160), rgb(140, 230, 255)), alpha = 0.3 },
			{ tex = "vfx_star4", amount = 6, life = NR(0.4, 0.7), size = 0.35, speed = NR(3, 5), drag = 4, color = cs(WHITE, rgb(255, 226, 90)) },
		},
	}

	S.PlanetOtter = { -- drifting belly-up in zero gravity: a lazy rock, paws patting the planet, which turns slowly; trick: a slow barrel roll hugging its planet
		tier = 5,
		trick = "orbit roll",
		dur = 2.4,
		burstAt = 0.5,
		idle = function(h: Data, t: number, a: number): CFrame
			local pat = pulse(t, 2.6, 0.3) + pulse(t - 0.35, 2.6, 0.3)
			h.spin += (0.7 * t) % PI2
			h.armAlt += 0.25 * pat * a
			h.headP += 0.12 * math.sin(t * 0.5) * a
			h.headY += 0.18 * math.sin(t * 0.33) * a
			h.tailY += 0.25 * math.sin(t * 1.4) * a
			return CFrame.new(0, h.h * 0.07 * math.sin(t * 0.9) * a, 0)
				* about(h.h * 0.4, 0, 0.04 * math.sin(t * 0.6) * a, 0.08 * math.sin(t * 0.25) * a, 0.08 * math.sin(t * 0.8) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local e = bell(u)
			h.spin += 9 * smooth(u)
			h.armP += 0.3 * e
			h.headP += 0.2 * e
			h.tailY += 0.4 * math.sin(u * 20) * e
			return CFrame.new(0, h.h * 0.35 * e, 0) * about(h.h * 0.4, 0, 0, 0, smooth(seg(u, 0.1, 0.9)) * PI2)
		end,
		aura = {
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.6, life = NR(1.2, 1.8), size = 0.3, speed = NR(0.1, 0.3), color = cs(WHITE, rgb(60, 230, 255)) },
			{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.4, life = NR(1.6, 2.2), size = 0.3, grow = 1.3, speed = NR(0.2, 0.4), accel = V(0, 0.4, 0), color = cs(rgb(240, 232, 214), rgb(60, 230, 255)), alpha = 0.35 },
		},
		burst = {
			{ tex = "vfx_ring", amount = 2, life = NR(0.6, 0.8), size = 1.5, grow = 3, flat = true, color = cs(rgb(255, 214, 120), rgb(60, 230, 255)), alpha = 0.25 },
			{ tex = "vfx_star4", amount = 16, life = NR(0.5, 0.9), size = 0.4, speed = NR(4, 7), drag = 3, color = cs(WHITE, rgb(60, 230, 255)) },
			{ tex = "vfx_nebula", alt = "vfx_glow", amount = 3, life = NR(0.9, 1.3), size = 1.1, grow = 1.6, speed = NR(1, 2), color = cs(rgb(64, 128, 178), rgb(60, 230, 255)), alpha = 0.45 },
		},
	}

	S.VoyagerAlbatross = { -- a long stately glide: slow banking, the solar wings barely beating, the dish head looking about; trick: a probe launch climb with a signal burst
		tier = 13,
		trick = "probe launch",
		dur = 2.6,
		burstAt = 0.7,
		idle = function(h: Data, t: number, a: number): CFrame
			local bank = math.sin(t * 0.45)
			h.wingR += (0.12 * math.sin(t * 1.4) + 0.08) * a
			h.wingP += 0.05 * math.sin(t * 0.7) * a
			h.headY += 0.35 * steps(t, 2.4, ALB_LOOK, 0.5) * a
			h.headP += 0.08 * math.sin(t * 0.9) * a
			h.tailY -= 0.15 * bank * a
			h.tailP += 0.08 * math.sin(t * 0.6) * a
			return CFrame.new(h.h * 0.05 * bank * a, h.h * 0.06 * math.sin(t * 0.7) * a, 0)
				* about(h.h * 0.5, 0, 0.03 * math.sin(t * 0.7) * a, 0.08 * bank * a, -0.12 * bank * a)
		end,
		play = function(h: Data, u: number): CFrame
			local e = bell(u)
			local up = smooth(seg(u, 0, 0.6)) * (1 - smooth(seg(u, 0.8, 1)))
			local flare = bell(seg(u, 0.6, 0.85))
			h.wingR += 0.7 * math.sin(u * 18) * e + 0.5 * flare
			h.headP += 0.4 * flare
			h.tailP += 0.3 * e
			return CFrame.new(0, h.h * 0.7 * up, -h.len * 0.05 * up)
				* about(h.h * 0.5, 0, -0.3 * up + 0.2 * flare, smooth(seg(u, 0.1, 0.75)) * PI2, 0.3 * bell(seg(u, 0.1, 0.75)))
		end,
		aura = {
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.5, life = NR(1.2, 1.8), size = 0.35, speed = NR(0.2, 0.5), color = cs(WHITE, rgb(255, 204, 84)) },
			{ tex = "vfx_spark", amount = 0.35, life = NR(0.4, 0.7), size = 0.24, speed = NR(0.2, 0.5), color = cs(WHITE, rgb(60, 200, 255)) },
			{ tex = "vfx_wisp", alt = "vfx_streak", amount = 0.15, life = NR(1, 1.6), size = 0.6, grow = 0.6, speed = NR(1, 2), spread = Vector2.new(30, 30), color = cs(rgb(250, 250, 255), rgb(60, 200, 255)), alpha = 0.4 },
		},
		burst = {
			{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.6, 0.6), size = 2.5, grow = 5, at = "head", color = cs(rgb(60, 200, 255)), alpha = 0.15 },
			{ tex = "vfx_ring", amount = 3, life = NR(0.6, 0.9), size = 1, grow = 5, at = "head", color = cs(WHITE, rgb(60, 200, 255)), alpha = 0.3 },
			{ tex = "vfx_star4", amount = 16, life = NR(0.5, 0.9), size = 0.45, speed = NR(5, 9), drag = 3, color = cs(WHITE, rgb(255, 204, 84)) },
			{ tex = "vfx_feather", alt = "vfx_streak", amount = 8, life = NR(0.9, 1.4), size = 0.4, speed = NR(3, 6), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(rgb(250, 250, 255), rgb(255, 204, 84)), light = 0.5 },
		},
	}

	S.DustArmadillo = { -- snuffling head nods, long-ear twitches and a busy little wag; trick: curls up and rolls a somersault in moon dust
		tier = 2,
		trick = "dust roll",
		dur = 1.6,
		burstAt = 0.85,
		idle = function(h: Data, t: number, a: number): CFrame
			local sniff = pulse(t, 2.8, 0.5)
			h.headP += (0.08 * math.sin(t * 1.3) - 0.25 * sniff) * a
			h.earR += 0.4 * pulse(t + 1.2, 3.3, 0.2) * a
			h.tailY += 0.3 * math.sin(t * 5) * a
			return CFrame.new(0, h.h * 0.01 * math.sin(t * 2.2) * a, 0) * CFrame.Angles(-0.04 * sniff * a, 0, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local curl = bell(seg(u, 0.05, 0.95))
			local roll = smooth(seg(u, 0.15, 0.85)) * PI2
			h.headP -= 0.7 * curl
			h.tailP -= 0.5 * curl
			h.earP -= 0.4 * curl
			return CFrame.new(0, h.h * 0.25 * arc(seg(u, 0.15, 0.85)), -h.len * 0.12 * curl) * about(h.h * 0.45, 0, -roll, 0, 0)
		end,
		aura = {
			{ tex = "vfx_dust", alt = "vfx_glow", amount = 0.5, life = NR(1.2, 1.8), size = 0.5, grow = 1.6, speed = NR(0.3, 0.6), spread = Vector2.new(80, 80), drag = 1, at = "feet", color = cs(rgb(235, 215, 190), rgb(170, 160, 170)), alpha = 0.55, light = 0 },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.5, life = NR(1, 1.5), size = 0.25, speed = NR(0.1, 0.4), color = cs(WHITE, rgb(140, 230, 255)) },
		},
		burst = {
			{ tex = "vfx_dust", alt = "vfx_glow", amount = 10, life = NR(0.6, 1), size = 0.8, grow = 1.8, speed = NR(3, 6), spread = Vector2.new(85, 85), drag = 5, at = "feet", color = cs(rgb(235, 215, 190), rgb(170, 160, 170)), alpha = 0.35, light = 0 },
			{ tex = "vfx_star4", amount = 8, life = NR(0.5, 0.8), size = 0.35, speed = NR(3, 5), drag = 4, color = cs(WHITE, rgb(140, 230, 255)) },
		},
	}

	S.SlumberKoala = { -- a sleepy head droop that jerks awake, slow ear flops and dozy sways; trick: a big yawn and stretch under its moon
		tier = 2,
		trick = "big yawn",
		dur = 1.8,
		burstAt = 0.45,
		idle = function(h: Data, t: number, a: number): CFrame
			local c = t % 5.5
			local droop = smooth(seg(c, 0, 3.6)) * (1 - smooth(seg(c, 4.6, 4.85)))
			h.headP -= 0.35 * droop * a
			h.headR += 0.12 * math.sin(t * 0.7) * a
			h.earR += (0.12 * math.sin(t * 1.1) + 0.3 * pulse(c - 4.6, 5.5, 0.3)) * a
			return CFrame.new(0, h.h * 0.008 * math.sin(t * 1.4) * a, 0) * CFrame.Angles(0, 0, 0.04 * math.sin(t * 0.7) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local yawn = bell(seg(u, 0.05, 0.75))
			local shake = bell(seg(u, 0.75, 1))
			h.headP += 0.55 * yawn
			h.headR += 0.25 * math.sin(u * 30) * shake
			h.earR += 0.6 * yawn + 0.3 * math.sin(u * 40) * shake
			return CFrame.new(0, h.h * 0.06 * yawn, 0) * about(0, 0, 0.12 * yawn, 0, 0)
		end,
		aura = {
			{ tex = "vfx_wisp", alt = "vfx_glow", amount = 0.4, life = NR(1.6, 2.4), size = 0.45, grow = 1.4, speed = NR(0.2, 0.4), accel = V(0, 0.4, 0), at = "head", color = cs(rgb(220, 205, 255), rgb(176, 160, 214)), alpha = 0.45 },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.6, life = NR(1, 1.6), size = 0.28, speed = NR(0.1, 0.4), color = cs(rgb(255, 250, 220), rgb(255, 226, 120)) },
		},
		burst = {
			{ tex = "vfx_star4", amount = 10, life = NR(0.6, 1), size = 0.4, speed = NR(2, 4), drag = 3, accel = V(0, 1, 0), at = "head", color = cs(WHITE, rgb(255, 226, 120)) },
			{ tex = "vfx_wisp", alt = "vfx_streak", amount = 4, life = NR(0.8, 1.2), size = 0.6, grow = 1.4, speed = NR(1, 2), at = "head", color = cs(rgb(230, 215, 255)), alpha = 0.35 },
		},
	}

	S.LunaMoth = { -- a soft fluttering drift with flickering wing beats and feathery antenna twitches; trick: a moonlit spiral climb
		tier = 3,
		trick = "moonlit spiral",
		dur = 2,
		burstAt = 0.5,
		idle = function(h: Data, t: number, a: number): CFrame
			local flick = pulse(t, 2.6, 0.5)
			h.wingR += (0.2 * math.sin(t * 6) + 0.35 * math.sin(t * 22) * flick) * a
			h.earR += 0.35 * pulse(t + 0.9, 3.1, 0.2) * a
			h.earP += 0.1 * math.sin(t * 1.7) * a
			return CFrame.new(h.h * 0.03 * math.sin(t * 0.9) * a, h.h * 0.05 * math.sin(t * 1.8) * a, 0)
				* CFrame.Angles(0.04 * math.sin(t * 1.8) * a, 0, -0.08 * math.sin(t * 0.9) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local e = bell(u)
			local turn = smooth(seg(u, 0.05, 0.95)) * PI2
			h.wingR += (0.3 + 0.5 * math.sin(u * 90)) * e
			h.earR += 0.4 * e
			return CFrame.new(h.h * 0.2 * math.sin(turn) * e, h.h * 0.45 * e, h.h * 0.2 * (1 - math.cos(turn)) * e) * CFrame.Angles(0, turn, 0)
		end,
		aura = {
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.6, life = NR(1, 1.6), size = 0.28, speed = NR(0.1, 0.4), accel = V(0, -0.2, 0), color = cs(rgb(230, 255, 210), rgb(255, 150, 200)) },
			{ tex = "vfx_wisp", alt = "vfx_glow", amount = 0.35, life = NR(1.6, 2.4), size = 0.5, grow = 1.4, speed = NR(0.1, 0.3), color = cs(rgb(255, 245, 200), rgb(190, 245, 170)), alpha = 0.5 },
		},
		burst = {
			{ tex = "vfx_spark", amount = 16, life = NR(0.6, 1), size = 0.3, speed = NR(2, 5), drag = 3, accel = V(0, -1, 0), color = cs(rgb(230, 255, 210), rgb(255, 150, 200)) },
			{ tex = "vfx_ring", amount = 1, life = NR(0.6, 0.6), size = 1.4, grow = 3.5, color = cs(rgb(255, 236, 150)), alpha = 0.25 },
		},
	}

	S.SeleneSwan = { -- a serene glide on its water ring: slow neck sweeps, half-raised wing breaths, the ring always turning; trick: a moonlit pirouette with a splash
		tier = 13,
		trick = "moon pirouette",
		dur = 2.6,
		burstAt = 0.78,
		idle = function(h: Data, t: number, a: number): CFrame
			local breath = pulse(t, 6, 2.2)
			h.headY += 0.18 * math.sin(t * 0.45) * a
			h.headP += (0.06 * math.sin(t * 0.9) - 0.15 * pulse(t + 2, 7, 1)) * a
			h.wingR += 0.3 * breath * a
			h.tailY += 0.15 * math.sin(t * 1.3) * a
			h.spin += (0.5 * t) % PI2
			return CFrame.new(0, h.h * 0.015 * math.sin(t * 1.2) * a, 0) * CFrame.Angles(0.02 * math.sin(t * 1.2 + 0.6) * a, 0, 0.02 * math.sin(t * 0.6) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local lift = smooth(seg(u, 0, 0.3)) * (1 - smooth(seg(u, 0.72, 0.82)))
			local turn = smooth(seg(u, 0.2, 0.75)) * PI2
			local splash = bell(seg(u, 0.75, 1))
			h.wingR += 0.9 * lift + 0.2 * math.sin(u * 40) * splash
			h.headP += 0.35 * lift
			h.tailP += 0.3 * lift
			h.spin += 8 * lift
			return CFrame.new(0, h.h * (0.18 * lift - 0.03 * splash), 0) * CFrame.Angles(0, turn, 0)
		end,
		aura = {
			{ tex = "vfx_ring", amount = 0.25, life = NR(1.6, 2.2), size = 1.4, grow = 2.5, flat = true, at = "feet", color = cs(rgb(200, 225, 255), rgb(150, 190, 255)), alpha = 0.5 },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.6), size = 0.32, speed = NR(0.1, 0.4), color = cs(WHITE, rgb(255, 226, 130)) },
			{ tex = "vfx_feather", alt = "vfx_spark", amount = 0.3, life = NR(1.8, 2.4), size = 0.3, speed = NR(0.2, 0.5), accel = V(0, -0.4, 0), spin = NR(-90, 90), color = cs(WHITE, rgb(200, 225, 255)), light = 0.5 },
		},
		burst = {
			{ tex = "vfx_raindrop", alt = "vfx_spark", amount = 18, life = NR(0.6, 1), size = 0.35, speed = NR(5, 9), spread = Vector2.new(50, 50), drag = 2, accel = V(0, -14, 0), at = "feet", color = cs(rgb(230, 245, 255), rgb(150, 190, 255)) },
			{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.6, 0.6), size = 2.5, grow = 5, flat = true, at = "feet", color = cs(rgb(200, 225, 255)), alpha = 0.15 },
			{ tex = "vfx_feather", alt = "vfx_streak", amount = 10, life = NR(0.9, 1.4), size = 0.4, speed = NR(3, 6), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(WHITE, rgb(150, 190, 255)), light = 0.5 },
			{ tex = "vfx_star4", amount = 20, life = NR(0.6, 1.1), size = 0.45, speed = NR(5, 9), drag = 4, at = "head", color = cs(WHITE, rgb(255, 226, 130)) },
		},
	}

	S.TwinkleSeahorse = { -- an upright bobbing hover with buzzing side fins, a curling tail and little head nods; trick: a rising star twirl
		tier = 2,
		trick = "star twirl",
		dur = 1.6,
		burstAt = 0.5,
		idle = function(h: Data, t: number, a: number): CFrame
			h.wingR += 0.3 * math.sin(t * 14) * a
			h.tailP += 0.25 * math.sin(t * 1.3) * a
			h.tailY += 0.12 * math.sin(t * 0.9) * a
			h.headP += (0.06 * math.sin(t * 1.3 + 1) - 0.2 * pulse(t, 3.4, 0.4)) * a
			return CFrame.new(0, h.h * 0.05 * math.sin(t * 1.3) * a, 0) * CFrame.Angles(0.05 * math.sin(t * 1.3 + 0.5) * a, 0, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local e = bell(u)
			h.wingR += 0.5 * math.sin(u * 60) * e
			h.tailP += 0.5 * e
			h.headP += 0.25 * e
			return CFrame.new(0, h.h * 0.3 * e, 0) * CFrame.Angles(0, smooth(seg(u, 0.1, 0.9)) * PI2, 0)
		end,
		aura = {
			{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.5, life = NR(1.4, 2), size = 0.25, grow = 1.3, speed = NR(0.2, 0.5), accel = V(0, 0.7, 0), color = cs(rgb(255, 200, 220), rgb(190, 150, 240)), alpha = 0.3 },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.6, life = NR(1, 1.6), size = 0.28, speed = NR(0.1, 0.4), color = cs(WHITE, rgb(255, 214, 90)) },
		},
		burst = {
			{ tex = "vfx_star4", amount = 12, life = NR(0.6, 1), size = 0.4, speed = NR(3, 6), drag = 4, color = cs(WHITE, rgb(255, 214, 90)) },
			{ tex = "vfx_bubble", alt = "vfx_glow", amount = 8, life = NR(0.6, 1), size = 0.35, grow = 1.4, speed = NR(2, 4), drag = 3, accel = V(0, 1, 0), color = cs(rgb(255, 200, 220), rgb(190, 150, 240)), alpha = 0.25 },
		},
	}

	S.DipperPelican = { -- a side-to-side waddle sway with pouch-heavy head bobs and tail flicks; trick: dips its pouch and tosses the stars up
		tier = 2,
		trick = "star scoop",
		dur = 1.7,
		burstAt = 0.55,
		idle = function(h: Data, t: number, a: number): CFrame
			h.headP += (0.08 * math.sin(t * 2.4) - 0.2 * pulse(t, 4.2, 0.6)) * a
			h.tailP += 0.3 * pulse(t + 1.5, 2.9, 0.25) * a
			h.wingR += 0.15 * pulse(t + 0.7, 3.6, 0.4) * a
			return CFrame.new(0, h.h * 0.01 * math.abs(math.sin(t * 2.4)) * a, 0) * CFrame.Angles(0, 0, 0.06 * math.sin(t * 2.4) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local dip = bell(seg(u, 0, 0.45))
			local toss = bell(seg(u, 0.45, 0.85))
			h.headP += -0.6 * dip + 0.6 * toss
			h.wingR += 0.5 * toss + 0.2 * math.sin(u * 50) * toss
			h.tailP += 0.4 * toss
			return CFrame.new(0, h.h * (0.15 * arc(seg(u, 0.45, 0.9)) - 0.03 * dip), 0) * about(0, 0, -0.2 * dip + 0.15 * toss, 0, 0)
		end,
		aura = {
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.65, life = NR(1, 1.5), size = 0.28, speed = NR(0.2, 0.5), accel = V(0, 0.3, 0), at = "head", color = cs(rgb(255, 250, 210), rgb(255, 214, 80)) },
			{ tex = "vfx_feather", alt = "vfx_spark", amount = 0.3, life = NR(1.6, 2.2), size = 0.28, speed = NR(0.2, 0.5), accel = V(0, -0.5, 0), spin = NR(-90, 90), color = cs(WHITE, rgb(190, 150, 240)), light = 0.4 },
		},
		burst = {
			{ tex = "vfx_star4", amount = 14, life = NR(0.7, 1.1), size = 0.45, speed = NR(4, 7), spread = Vector2.new(30, 30), drag = 2, accel = V(0, -4, 0), at = "head", color = cs(WHITE, rgb(255, 214, 80)) },
			{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 6, life = NR(0.6, 1), size = 0.4, speed = NR(1, 3), at = "head", color = cs(rgb(255, 250, 210), rgb(150, 90, 230)) },
		},
	}

	S.NovaCaterpillar = { -- nibbling head bobs, bobbing star-ball antennae and an inchworm ripple to the tail; trick: rears up and pops a nova
		tier = 3,
		trick = "nova pop",
		dur = 1.8,
		burstAt = 0.45,
		idle = function(h: Data, t: number, a: number): CFrame
			local nib = pulse(t, 0.45, 0.2) * pulse(t, 4, 1.6)
			h.headP -= 0.2 * nib * a
			h.headY += 0.1 * math.sin(t * 0.6) * a
			h.earR += 0.25 * math.sin(t * 2.6) * a
			h.earP += 0.15 * math.sin(t * 1.9) * a
			h.tailY += 0.2 * math.sin(t * 1.4) * a
			h.tailP += 0.15 * math.sin(t * 2.2 - 1) * a
			return CFrame.new(0, h.h * 0.015 * math.sin(t * 2.2) * a, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local rear = smooth(seg(u, 0, 0.35)) * (1 - smooth(seg(u, 0.6, 0.9)))
			local pop = bell(seg(u, 0.4, 0.7))
			h.headP += 0.4 * rear
			h.earR += 0.7 * pop
			h.tailP += 0.3 * rear
			return CFrame.new(0, h.h * 0.08 * pop, 0) * about(0, h.len * 0.35, 0.45 * rear, 0, 0)
		end,
		aura = {
			{ tex = "vfx_nebula", alt = "vfx_glow", amount = 0.35, life = NR(1.8, 2.6), size = 0.6, grow = 1.4, speed = NR(0.1, 0.3), spin = NR(-20, 20), color = cs(rgb(255, 90, 190), rgb(255, 150, 80)), alpha = 0.55 },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.65, life = NR(1, 1.6), size = 0.28, speed = NR(0.1, 0.4), at = "head", color = cs(WHITE, rgb(255, 150, 226)) },
		},
		burst = {
			{ tex = "vfx_burst_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.5, 0.5), size = 2, grow = 1.5, at = "head", color = cs(rgb(255, 250, 230), rgb(255, 90, 190)), alpha = 0.15 },
			{ tex = "vfx_star4", amount = 18, life = NR(0.6, 1), size = 0.4, speed = NR(4, 8), drag = 4, at = "head", color = cs(WHITE, rgb(255, 150, 226)) },
			{ tex = "vfx_nebula", alt = "vfx_glow", amount = 4, life = NR(0.9, 1.3), size = 1.1, grow = 1.6, speed = NR(1, 2), color = cs(rgb(255, 90, 190), rgb(255, 150, 80)), alpha = 0.45 },
		},
	}

	S.MeteorManta = { -- a gliding swim: slow rolling wing strokes, a banking drift and a whipping meteor tail; trick: a blazing loop-the-loop
		tier = 3,
		trick = "meteor loop",
		dur = 2,
		burstAt = 0.5,
		idle = function(h: Data, t: number, a: number): CFrame
			local w = t * 1.6
			h.wingR += 0.35 * math.sin(w) * a
			h.wingP += 0.1 * math.sin(w - 1) * a
			h.tailY += 0.3 * math.sin(w - 1.5) * a
			h.tailP += 0.15 * math.sin(w * 0.5) * a
			return CFrame.new(h.h * 0.15 * math.sin(t * 0.5) * a, h.h * 0.12 * math.sin(w + 0.8) * a, 0)
				* CFrame.Angles(0.05 * math.sin(w + 0.4) * a, 0, -0.1 * math.sin(t * 0.5) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local e = bell(u)
			local loop = smooth(seg(u, 0.1, 0.9)) * PI2
			h.wingR += 0.6 * math.sin(u * 25) * e
			h.tailP += 0.5 * e
			return CFrame.new(0, (h.h * 0.5 + h.len * 0.5) * e, 0) * about(h.h * 0.5, 0, loop, 0, 0) -- lifted half its length so the loop clears the ground
		end,
		aura = {
			{ tex = "vfx_ember", alt = "vfx_spark", amount = 0.6, life = NR(0.5, 0.9), size = 0.22, speed = NR(0.5, 1.2), spread = Vector2.new(25, 25), color = cs(rgb(255, 220, 150), rgb(255, 120, 90)) },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(1, 1.6), size = 0.28, speed = NR(0.1, 0.4), color = cs(WHITE, rgb(110, 240, 200)) },
		},
		burst = {
			{ tex = "vfx_flame_fb", alt = "vfx_glow", book = "loop", amount = 8, life = NR(0.4, 0.7), size = 0.7, grow = 0.6, speed = NR(4, 7), spread = Vector2.new(30, 30), drag = 3, color = cs(rgb(255, 230, 140), rgb(255, 120, 90)), alpha = 0.2 },
			{ tex = "vfx_ember", alt = "vfx_spark", amount = 14, life = NR(0.5, 0.9), size = 0.25, speed = NR(4, 8), drag = 3, accel = V(0, -4, 0), color = cs(rgb(255, 240, 180), rgb(255, 120, 90)) },
			{ tex = "vfx_star4", amount = 8, life = NR(0.5, 0.8), size = 0.35, speed = NR(3, 6), drag = 4, color = cs(WHITE, rgb(110, 240, 200)) },
		},
	}

	-- Section 7, Day 17 wave 1: PetStyles entries for CinderSalamander, AshVulture, BlazePanda, DuneCamel.
	-- Paste into src/client/Pets/PetStyles.luau (Uncommon = tier 2, Rare = tier 3). Handles driven, all in the sculpts:
	--   CinderSalamander Head, Tail | AshVulture Head, WingL/WingR, Tail | BlazePanda Head, EarL/EarR, Tail
	--   DuneCamel Head, EarL/EarR, Tail

	S.CinderSalamander = { -- a low lazy sway with the tail swinging and slow head lifts; trick: flips its tail flame up into a flare
		tier = 2,
		trick = "tail flare",
		dur = 1.5,
		burstAt = 0.5,
		idle = function(h: Data, t: number, a: number): CFrame
			local s = math.sin(t * 2.2)
			h.tailY += 0.4 * math.sin(t * 2.2 + 1) * a
			h.tailP += 0.1 * a
			h.headY += 0.18 * s * a
			h.headP += 0.15 * pulse(t, 3.6, 0.6) * a
			return CFrame.Angles(0, 0.05 * s * a, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local e = bell(u)
			local flick = bell(seg(u, 0.3, 0.6))
			h.tailP += 0.6 * e + 0.3 * flick
			h.tailY += 0.4 * math.sin(u * PI * 6) * e
			h.headP += 0.3 * e
			return CFrame.new(0, h.h * 0.1 * arc(seg(u, 0.3, 0.7)), 0) * CFrame.Angles(0, 0.2 * math.sin(u * PI2) * e, 0)
		end,
		aura = {
			{ tex = "vfx_ember", alt = "vfx_spark", amount = 0.7, life = NR(0.7, 1.1), size = 0.2, speed = NR(0.5, 1), spread = Vector2.new(20, 20), accel = V(0, 1.2, 0), color = cs(rgb(255, 214, 70), rgb(255, 96, 30)) },
			{ tex = "vfx_flame_fb", alt = "vfx_glow", book = "loop", amount = 0.3, life = NR(0.4, 0.7), size = 0.35, grow = 0.4, speed = NR(0.4, 0.8), accel = V(0, 1.4, 0), color = cs(rgb(255, 220, 80), rgb(255, 96, 30)), alpha = 0.25 },
		},
		burst = {
			{ tex = "vfx_burst_fb", alt = "vfx_glow", book = "once", amount = 1, life = NR(0.4, 0.5), size = 1.1, grow = 1.4, color = cs(rgb(255, 220, 80), rgb(255, 96, 30)), alpha = 0.2 },
			{ tex = "vfx_ember", alt = "vfx_spark", amount = 10, life = NR(0.5, 0.9), size = 0.26, speed = NR(3, 6), drag = 3, accel = V(0, -3, 0), color = cs(rgb(255, 240, 150), rgb(255, 96, 30)) },
		},
	}

	S.AshVulture = { -- hunched shoulder shrugs, a peering bald head and a slow hover; trick: spreads its wings in a sun pose with a hop
		tier = 2,
		trick = "sun spread",
		dur = 1.8,
		burstAt = 0.3,
		idle = function(h: Data, t: number, a: number): CFrame
			local shrug = pulse(t, 3.2, 0.6)
			h.wingR += (0.08 + 0.35 * shrug) * a
			h.headP -= 0.2 * pulse(t + 1.5, 2.8, 0.35) * a
			h.headY += 0.3 * math.sin(t * 0.6) * a
			h.tailP += 0.1 * math.sin(t * 2) * a
			return CFrame.new(0, h.h * 0.03 * math.sin(t * 2) * a, 0) * CFrame.Angles(0.04 * shrug * a, 0, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local open = smooth(seg(u, 0, 0.25)) * (1 - smooth(seg(u, 0.8, 1)))
			h.wingR += 1.1 * open + 0.15 * math.sin(u * 40) * open
			h.headP += 0.3 * open
			h.tailP += 0.4 * open
			return CFrame.new(0, h.h * 0.18 * arc(seg(u, 0.2, 0.6)), 0)
		end,
		aura = {
			{ tex = "vfx_ember", alt = "vfx_spark", amount = 0.5, life = NR(0.8, 1.3), size = 0.18, speed = NR(0.3, 0.8), accel = V(0, 0.8, 0), color = cs(rgb(255, 160, 90), rgb(255, 90, 50)) },
			{ tex = "vfx_dust", alt = "vfx_glow", amount = 0.5, life = NR(1.4, 2), size = 0.3, grow = 1.6, speed = NR(0.1, 0.4), accel = V(0, 0.4, 0), color = cs(rgb(190, 180, 176), rgb(120, 110, 110)), alpha = 0.45, light = 0 },
		},
		burst = {
			{ tex = "vfx_feather", alt = "vfx_streak", amount = 6, life = NR(0.9, 1.4), size = 0.35, speed = NR(3, 5), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(rgb(206, 196, 190), rgb(70, 56, 60)), light = 0.2 },
			{ tex = "vfx_ember", alt = "vfx_spark", amount = 10, life = NR(0.5, 0.9), size = 0.25, speed = NR(3, 6), drag = 3, color = cs(rgb(255, 200, 120), rgb(255, 90, 50)) },
		},
	}

	S.BlazePanda = { -- curious head tilts, ear flicks and a slow swing of the big ringed tail; trick: a surprised stand on its hind legs
		tier = 3,
		trick = "surprise stand",
		dur = 1.8,
		burstAt = 0.3,
		idle = function(h: Data, t: number, a: number): CFrame
			h.tailY += 0.4 * math.sin(t * 1.1) * a
			h.tailP += 0.12 * a
			h.headR += 0.3 * pulse(t, 3.9, 1) * a
			h.headY += 0.15 * math.sin(t * 0.5) * a
			h.earR += 0.3 * pulse(t + 1.2, 2.6, 0.2) * a
			return CFrame.Angles(0, 0.04 * math.sin(t * 0.55) * a, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local up = smooth(seg(u, 0.05, 0.3)) * (1 - smooth(seg(u, 0.75, 0.95)))
			h.headP += 0.25 * up
			h.earR += 0.5 * up
			h.tailP += 0.6 * up
			h.tailY += 0.3 * math.sin(u * 30) * up
			return about(0, h.len * 0.3, 0.5 * up, 0, 0)
		end,
		aura = {
			{ tex = "vfx_ember", alt = "vfx_spark", amount = 0.7, life = NR(0.8, 1.3), size = 0.22, speed = NR(0.4, 0.9), spread = Vector2.new(25, 25), accel = V(0, 1, 0), color = cs(rgb(255, 230, 120), rgb(255, 120, 40)) },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.3, life = NR(1, 1.5), size = 0.24, speed = NR(0.1, 0.3), color = cs(WHITE, rgb(255, 214, 80)) },
		},
		burst = {
			{ tex = "vfx_ember", alt = "vfx_spark", amount = 14, life = NR(0.5, 0.9), size = 0.3, speed = NR(4, 7), drag = 3, accel = V(0, -3, 0), color = cs(rgb(255, 240, 150), rgb(255, 110, 40)) },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 6, life = NR(0.6, 1), size = 0.35, speed = NR(2, 4), drag = 3, at = "head", color = cs(WHITE, rgb(255, 214, 80)) },
		},
	}

	S.DuneCamel = { -- a slow sway with sideways chewing, ear flicks and smoke from the humps; trick: tosses its head and puffs smoke
		tier = 3,
		trick = "hump puff",
		dur = 1.8,
		burstAt = 0.45,
		idle = function(h: Data, t: number, a: number): CFrame
			h.headR += 0.06 * math.sin(t * 5) * a
			h.headP += 0.1 * math.sin(t * 0.8) * a
			h.earR += 0.3 * pulse(t + 0.8, 3.1, 0.2) * a
			h.tailY += 0.3 * math.sin(t * 2.4) * a
			return CFrame.Angles(0, 0, 0.03 * math.sin(t * 1.2) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local e = bell(u)
			local puff = bell(seg(u, 0.35, 0.6))
			local stamp = arc(seg(u, 0.1, 0.3)) + arc(seg(u, 0.6, 0.8))
			h.headP += 0.45 * e
			h.earR += 0.5 * puff
			h.tailY += 0.5 * math.sin(u * 30) * e
			return about(0, h.len * 0.3, 0.1 * stamp, 0, 0)
		end,
		aura = {
			{ tex = "vfx_dust", alt = "vfx_glow", amount = 0.6, life = NR(1.4, 2), size = 0.4, grow = 1.8, speed = NR(0.3, 0.6), accel = V(0, 0.8, 0), color = cs(rgb(150, 120, 110), rgb(90, 76, 72)), alpha = 0.4, light = 0 },
			{ tex = "vfx_ember", alt = "vfx_spark", amount = 0.4, life = NR(0.7, 1.1), size = 0.2, speed = NR(0.4, 0.9), accel = V(0, 1.2, 0), color = cs(rgb(255, 200, 110), rgb(255, 130, 40)) },
		},
		burst = {
			{ tex = "vfx_dust", alt = "vfx_glow", amount = 8, life = NR(0.9, 1.4), size = 0.7, grow = 2, speed = NR(1.5, 3), drag = 3, accel = V(0, 1.5, 0), color = cs(rgb(160, 130, 120), rgb(90, 76, 72)), alpha = 0.35, light = 0 },
			{ tex = "vfx_ember", alt = "vfx_spark", amount = 12, life = NR(0.5, 0.9), size = 0.28, speed = NR(3, 6), drag = 3, accel = V(0, 2, 0), color = cs(rgb(255, 220, 140), rgb(255, 130, 40)) },
			{ tex = "vfx_ring", amount = 1, life = NR(0.5, 0.5), size = 1.2, grow = 3.5, flat = true, at = "feet", color = cs(rgb(236, 190, 130)), alpha = 0.3 },
		},
	}

	-- Section 8, Day 17 wave 1: PetStyles entries for RingletSeal, HollyCardinal, GlacierOx, IcefallKoi.
	-- Paste into src/client/Pets/PetStyles.luau (Uncommon = tier 2, Rare = tier 3). Handles driven, all in the sculpts:
	--   RingletSeal Head, Ring (spin), Tail | HollyCardinal Head, WingL/WingR, Tail | GlacierOx Head, Tail
	--   IcefallKoi FinL/FinR (wing role), Tail

	S.RingletSeal = { -- a happy belly rock with its nose up, the Saturn ring always turning on it; trick: tosses the ring and catches it
		tier = 2,
		trick = "ring toss",
		dur = 1.6,
		burstAt = 0.35,
		idle = function(h: Data, t: number, a: number): CFrame
			local rock = math.sin(t * 1.8)
			h.spin += (1.2 * t) % PI2
			h.headP += (0.12 + 0.06 * math.sin(t * 2.6)) * a
			h.headR += 0.1 * rock * a
			h.tailY += 0.3 * math.sin(t * 5) * a
			return CFrame.Angles(0.03 * rock * a, 0, 0.05 * rock * a)
		end,
		play = function(h: Data, u: number): CFrame
			local e = bell(u)
			local toss = bell(seg(u, 0.2, 0.5))
			h.headP += 0.5 * toss - 0.2 * bell(seg(u, 0.55, 0.8))
			h.spin += 10 * e
			h.tailY += 0.5 * math.sin(u * 30) * e
			return CFrame.new(0, h.h * 0.15 * arc(seg(u, 0.15, 0.5)), 0)
		end,
		aura = {
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.6, life = NR(1, 1.5), size = 0.24, speed = NR(0.1, 0.3), at = "head", color = cs(WHITE, rgb(255, 210, 90)) },
			{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.4, life = NR(1.4, 2), size = 0.22, grow = 1.3, speed = NR(0.2, 0.5), accel = V(0, 0.5, 0), color = cs(rgb(240, 250, 255), rgb(200, 230, 255)), alpha = 0.3 },
		},
		burst = {
			{ tex = "vfx_star4", amount = 10, life = NR(0.5, 0.8), size = 0.35, speed = NR(3, 5), drag = 4, at = "head", color = cs(WHITE, rgb(255, 210, 90)) },
			{ tex = "vfx_ring", amount = 1, life = NR(0.5, 0.5), size = 0.8, grow = 3, at = "head", color = cs(rgb(255, 210, 90)), alpha = 0.25 },
		},
	}

	S.HollyCardinal = { -- perky head cocks, crest bobs and tail flicks with little hops; trick: shakes the snow off with a hop and a twirl
		tier = 2,
		trick = "snow shake",
		dur = 1.6,
		burstAt = 0.35,
		idle = function(h: Data, t: number, a: number): CFrame
			local hop = pulse(t + 0.7, 2.9, 0.28)
			h.headR += 0.3 * pulse(t, 3.3, 0.5) * a
			h.headP += 0.1 * math.sin(t * 3.5) * a
			h.wingR += 0.2 * pulse(t + 1.6, 2.2, 0.25) * a
			h.tailP += 0.3 * pulse(t + 0.4, 2.6, 0.22) * a
			return CFrame.new(0, h.h * 0.05 * hop * a, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local e = bell(u)
			local shake = math.sin(u * 50) * e
			h.wingR += 0.5 * e + 0.2 * shake
			h.headR += 0.35 * shake
			h.tailY += 0.4 * shake
			return CFrame.new(0, h.h * 0.12 * arc(seg(u, 0.1, 0.45)), 0) * CFrame.Angles(0, smooth(seg(u, 0.45, 0.9)) * PI2, 0)
		end,
		aura = {
			{ tex = "vfx_snowflake", alt = "vfx_star4", amount = 0.6, life = NR(1.6, 2.4), size = 0.24, speed = NR(0.1, 0.3), accel = V(0, -0.3, 0), spin = NR(-40, 40), color = cs(rgb(240, 250, 255), rgb(176, 226, 255)) },
			{ tex = "vfx_feather", alt = "vfx_spark", amount = 0.3, life = NR(1.6, 2.2), size = 0.26, speed = NR(0.2, 0.5), accel = V(0, -0.5, 0), spin = NR(-90, 90), color = cs(rgb(228, 44, 52), rgb(176, 24, 40)), light = 0.2 },
		},
		burst = {
			{ tex = "vfx_snowflake", alt = "vfx_star4", amount = 14, life = NR(0.7, 1.2), size = 0.32, speed = NR(3, 6), spread = Vector2.new(70, 70), drag = 3, accel = V(0, -2, 0), spin = NR(-120, 120), color = cs(rgb(240, 250, 255), rgb(176, 226, 255)) },
			{ tex = "vfx_feather", alt = "vfx_streak", amount = 5, life = NR(0.9, 1.4), size = 0.35, speed = NR(3, 5), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(rgb(228, 44, 52), rgb(176, 24, 40)), light = 0.2 },
		},
	}

	S.GlacierOx = { -- a heavy slow sway with head swings, snorts and a wagging tail; trick: rears up and stamps an ice crack
		tier = 3,
		trick = "ice stamp",
		dur = 1.9,
		burstAt = 0.5,
		idle = function(h: Data, t: number, a: number): CFrame
			local snort = pulse(t, 4.1, 0.4)
			h.headY += 0.15 * math.sin(t * 0.6) * a
			h.headP -= 0.15 * snort * a
			h.tailY += 0.3 * math.sin(t * 4) * a
			return CFrame.new(0, h.h * 0.01 * math.sin(t * 1.4) * a, 0) * CFrame.Angles(0, 0, 0.03 * math.sin(t * 0.7) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local rear = arc(seg(u, 0.1, 0.45))
			local slam = bell(seg(u, 0.45, 0.6))
			h.headP += 0.3 * rear - 0.5 * slam
			h.tailY += 0.5 * math.sin(u * 30) * bell(u)
			return about(0, h.len * 0.3, 0.18 * rear, 0, 0) * CFrame.Angles(0, 0, 0.04 * math.sin(u * 60) * slam)
		end,
		aura = {
			{ tex = "vfx_snowflake", alt = "vfx_star4", amount = 0.6, life = NR(1.6, 2.4), size = 0.28, speed = NR(0.1, 0.3), accel = V(0, -0.3, 0), spin = NR(-40, 40), color = cs(rgb(240, 250, 255), rgb(150, 230, 255)) },
			{ tex = "vfx_shard", alt = "vfx_star4", amount = 0.35, life = NR(0.9, 1.4), size = 0.22, speed = NR(0.1, 0.4), spin = NR(-60, 60), color = cs(WHITE, rgb(150, 230, 255)) },
		},
		burst = {
			{ tex = "vfx_shard", alt = "vfx_star4", amount = 14, life = NR(0.5, 0.9), size = 0.38, speed = NR(4, 7), spread = Vector2.new(70, 70), drag = 3, accel = V(0, -6, 0), spin = NR(-200, 200), at = "feet", color = cs(WHITE, rgb(150, 230, 255)) },
			{ tex = "vfx_ring", amount = 1, life = NR(0.5, 0.5), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(150, 230, 255)), alpha = 0.25 },
			{ tex = "vfx_snowflake", alt = "vfx_star4", amount = 8, life = NR(0.8, 1.2), size = 0.3, speed = NR(2, 4), drag = 3, accel = V(0, -1, 0), color = cs(rgb(240, 250, 255), rgb(150, 230, 255)) },
		},
	}

	S.IcefallKoi = { -- an S-curve swim with the veil tail and fan fins out of phase; trick: leaps up the icefall in a spiral
		tier = 3,
		trick = "icefall leap",
		dur = 2,
		burstAt = 0.5,
		idle = function(h: Data, t: number, a: number): CFrame
			local w = t * 1.8
			h.tailY += 0.4 * math.sin(w + 1.2) * a
			h.wingR += 0.25 * math.sin(w * 1.5) * a
			return CFrame.new(h.h * 0.05 * math.sin(w - 1.2) * a, h.h * 0.05 * math.sin(w * 0.5) * a, 0) * CFrame.Angles(0, 0.12 * math.sin(w) * a, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local e = bell(u)
			h.tailY += 0.6 * math.sin(u * 40) * e
			h.wingR += 0.5 * e
			return CFrame.new(0, h.h * 0.8 * arc(seg(u, 0.05, 0.95)), 0) * about(h.h * 0.5, 0, 0.5 * math.cos(u * PI) * e, smooth(seg(u, 0.2, 0.8)) * PI2, 0)
		end,
		aura = {
			{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.5, life = NR(1.4, 2), size = 0.26, grow = 1.3, speed = NR(0.3, 0.6), accel = V(0, 0.6, 0), color = cs(rgb(220, 248, 255), rgb(150, 220, 255)), alpha = 0.3 },
			{ tex = "vfx_shard", alt = "vfx_star4", amount = 0.35, life = NR(0.9, 1.4), size = 0.22, speed = NR(0.1, 0.4), spin = NR(-60, 60), color = cs(WHITE, rgb(255, 214, 90)) },
		},
		burst = {
			{ tex = "vfx_raindrop", alt = "vfx_spark", amount = 16, life = NR(0.6, 1), size = 0.32, speed = NR(5, 9), spread = Vector2.new(50, 50), drag = 2, accel = V(0, -14, 0), color = cs(rgb(230, 250, 255), rgb(120, 214, 255)) },
			{ tex = "vfx_shard", alt = "vfx_star4", amount = 10, life = NR(0.5, 0.9), size = 0.38, speed = NR(4, 7), drag = 3, spin = NR(-200, 200), color = cs(WHITE, rgb(120, 214, 255)) },
		},
	}

	-- Section 9, Day 17 wave 1: paste into src/client/Pets/PetStyles.luau under the matching rarity headings.
	-- Handles driven (all exist in the built sculpts): NeonAxolotl Head, EarL/EarR (gills), Tail; CircuitCobra Head, Tail,
	-- Halo (spin); PhotonMantis Head, EarL/EarR (feelers), ArmL/ArmR (blades), WingL/WingR, Halo (spin); BeamCow Head,
	-- EarL/EarR, Tail, Crown (the saucer, spin). Leg parts are LegFL.. (no ROLE), so legsP is not used. BeamCow's Star
	-- has no ROLE: it circles by its own "orbit" Motion only.

	-- Epic ---------------------------------------------------------------------------------------------------------------

	S.NeonAxolotl = { -- a slow waddle sway with fluttering gills and a lazy tail swish; trick: a happy wiggle hop that blows bubbles
		tier = 4,
		trick = "bubble wiggle",
		dur = 1.8,
		burstAt = 0.45,
		idle = function(h: Data, t: number, a: number): CFrame
			h.earR += (0.1 * math.sin(t * 5) + 0.3 * pulse(t + 0.3, 2.6, 0.4)) * a
			h.tailY += 0.3 * math.sin(t * 1.4) * a
			h.headR += 0.1 * math.sin(t * 0.7) * a
			return CFrame.new(0, h.h * 0.02 * math.abs(math.sin(t * 1.4)) * a, 0)
				* CFrame.Angles(0, 0.06 * math.sin(t * 0.7) * a, 0.04 * math.sin(t * 1.4) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local e = bell(u)
			local hop = arc(seg(u, 0.2, 0.6))
			h.tailY += 0.6 * math.sin(u * 40) * e
			h.earR += 0.5 * e
			h.headP += 0.25 * hop
			return CFrame.new(0, h.h * 0.35 * hop, 0) * CFrame.Angles(0, 0.35 * math.sin(u * PI2 * 2) * e, 0.12 * math.sin(u * 30) * e)
		end,
		aura = {
			{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.5, life = NR(1.2, 1.8), size = 0.24, grow = 1.3, speed = NR(0.3, 0.6), accel = V(0, 0.5, 0), color = cs(WHITE, rgb(120, 255, 170)), alpha = 0.3 },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(1, 1.5), size = 0.24, color = cs(WHITE, rgb(255, 150, 200)) },
		},
		burst = {
			{ tex = "vfx_bubble", alt = "vfx_glow", amount = 14, life = NR(0.6, 1.1), size = 0.35, grow = 1.4, speed = NR(2, 4), drag = 2, accel = V(0, 3, 0), color = cs(WHITE, rgb(120, 255, 170)), alpha = 0.25 },
			{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.2, grow = 3.5, flat = true, at = "feet", color = cs(rgb(255, 150, 200)), alpha = 0.25 },
		},
	}

	-- Sacred -------------------------------------------------------------------------------------------------------------

	S.CircuitCobra = { -- a swaying coil with servo glances, a flicking tail tip and the holo ring always turning; trick: rears, then strikes in a burst of circuit sparks
		tier = 7,
		trick = "circuit strike",
		dur = 1.9,
		burstAt = 0.55,
		idle = function(h: Data, t: number, a: number): CFrame
			h.spin += (1.2 * t) % PI2
			h.tailY += 0.4 * math.sin(t * 2.2) * a
			h.headY += 0.3 * steps(t, 1.5, MECH_LOOK, 0.12) * a
			h.headR += 0.12 * math.sin(t * 1.1) * a
			return about(h.h * 0.15, 0, 0.03 * math.sin(t * 0.8) * a, 0, 0.07 * math.sin(t * 1.1) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local rear = smooth(seg(u, 0, 0.35)) * (1 - smooth(seg(u, 0.45, 0.55)))
			local strike = bell(seg(u, 0.45, 0.7))
			h.headP += 0.3 * rear - 0.35 * strike
			h.spin += 12 * bell(u)
			h.tailY += 0.6 * math.sin(u * 35) * rear
			return CFrame.new(0, h.h * 0.08 * rear, -h.h * 0.12 * strike) * about(h.h * 0.15, 0, 0.12 * rear - 0.25 * strike, 0, 0)
		end,
		aura = {
			{ tex = "vfx_spark", amount = 0.5, life = NR(0.3, 0.6), size = 0.24, speed = NR(0, 0.3), color = cs(WHITE, rgb(90, 255, 150)) },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(1, 1.5), size = 0.26, color = cs(WHITE, rgb(176, 96, 255)) },
			{ tex = "vfx_lightning_fb", alt = "vfx_spark", book = "random", amount = 0.3, life = NR(0.2, 0.35), size = 0.45, color = cs(rgb(220, 255, 230), rgb(90, 255, 150)) },
		},
		burst = {
			{ tex = "vfx_lightning_fb", alt = "vfx_spark", book = "random", amount = 8, life = NR(0.2, 0.4), size = 0.7, speed = NR(1, 3), color = cs(WHITE, rgb(90, 255, 150)) },
			{ tex = "vfx_spark", amount = 18, life = NR(0.3, 0.6), size = 0.32, speed = NR(6, 9), drag = 5, color = cs(WHITE, rgb(176, 96, 255)) },
			{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(176, 96, 255)), alpha = 0.25 },
		},
	}

	-- Divine -------------------------------------------------------------------------------------------------------------

	S.PhotonMantis = { -- a leaf-like rock with blades held high, head swivels that hold, feeler twitches and the holo ring turning; trick: a cross slash of light
		tier = 8,
		trick = "photon slash",
		dur = 1.8,
		burstAt = 0.5,
		idle = function(h: Data, t: number, a: number): CFrame
			h.spin += (1.2 * t) % PI2
			h.armP += 0.08 * math.sin(t * 1.3) * a
			h.armAlt += 0.06 * math.sin(t * 2.1) * a
			h.headY += 0.45 * steps(t, 1.8, OWL_LOOK, 0.2) * a
			h.earR += 0.25 * pulse(t + 0.7, 2.3, 0.15) * a
			h.wingR += 0.08 * math.sin(t * 3) * a
			return CFrame.new(0, 0, h.h * 0.02 * math.sin(t * 1.6) * a) * CFrame.Angles(0, 0, 0.04 * math.sin(t * 1.6) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local raise = smooth(seg(u, 0, 0.3)) * (1 - smooth(seg(u, 0.8, 1)))
			local slash = bell(seg(u, 0.35, 0.6))
			local hop = arc(seg(u, 0.3, 0.6))
			h.armP += 0.7 * raise - 1.0 * slash
			h.armAlt += 0.4 * math.sin(seg(u, 0.35, 0.75) * PI2) * raise
			h.wingR += 0.6 * raise
			h.headP += 0.15 * raise - 0.1 * slash
			h.spin += 12 * bell(u)
			return CFrame.new(0, h.h * 0.25 * hop, -h.h * 0.08 * slash)
		end,
		aura = {
			{ tex = "vfx_spark", amount = 0.5, life = NR(0.3, 0.6), size = 0.24, speed = NR(0, 0.3), color = cs(WHITE, rgb(90, 230, 255)) },
			{ tex = "vfx_feather", amount = 0.3, life = NR(1.6, 2.2), size = 0.3, speed = NR(0.2, 0.5), accel = V(0, -0.5, 0), spin = NR(-90, 90), color = cs(WHITE, rgb(196, 250, 255)), light = 0.4 },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(1, 1.5), size = 0.26, color = cs(WHITE, rgb(150, 255, 96)) },
		},
		burst = {
			{ tex = "vfx_wisp", alt = "vfx_streak", amount = 8, life = NR(0.4, 0.7), size = 0.6, grow = 0.5, speed = NR(6, 10), spread = Vector2.new(25, 25), drag = 4, color = cs(rgb(200, 250, 255), rgb(90, 230, 255)), alpha = 0.25 },
			{ tex = "vfx_feather", alt = "vfx_streak", amount = 6, life = NR(0.9, 1.4), size = 0.4, speed = NR(3, 5), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(WHITE, rgb(196, 250, 255)), light = 0.4 },
			{ tex = "vfx_spark", amount = 16, life = NR(0.3, 0.6), size = 0.32, speed = NR(6, 9), drag = 5, color = cs(WHITE, rgb(150, 255, 96)) },
			{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(90, 230, 255)), alpha = 0.25 },
		},
	}

	-- Celestial ----------------------------------------------------------------------------------------------------------

	S.BeamCow = { -- a lazy chew-and-look with ear flicks and a swishing tail, the beam lifting it a little, the saucer always turning; trick: beamed up in a slow spin
		tier = 9,
		trick = "beam up",
		dur = 2.4,
		burstAt = 0.55,
		idle = function(h: Data, t: number, a: number): CFrame
			h.spin += (1.0 * t) % PI2
			h.tailY += 0.35 * math.sin(t * 1.5) * a
			h.earR += 0.3 * pulse(t + 0.9, 2.7, 0.18) * a
			h.headP += 0.06 * math.sin(t * 4) * pulse(t, 3.2, 1.2) * a
			h.headY += 0.25 * steps(t, 2.2, OWL_LOOK, 0.3) * a
			return CFrame.new(0, h.h * 0.03 * (0.5 + 0.5 * math.sin(t * 1.2)) * a, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local up = smooth(seg(u, 0, 0.55)) * (1 - smooth(seg(u, 0.75, 1)))
			h.spin += 16 * bell(u)
			h.headP += 0.35 * up
			h.tailY += 0.5 * math.sin(u * 25) * up
			h.earR += 0.4 * up
			return CFrame.new(0, h.h * 0.4 * up, 0) * CFrame.Angles(0, smooth(seg(u, 0.1, 0.85)) * PI2, 0.06 * math.sin(u * 12) * up)
		end,
		aura = {
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.6), size = 0.28, color = cs(WHITE, rgb(255, 236, 160)) },
			{ tex = "vfx_spark", amount = 0.45, life = NR(0.4, 0.7), size = 0.24, speed = NR(0, 0.4), color = cs(WHITE, rgb(90, 255, 150)) },
			{ tex = "vfx_glow", amount = 0.2, life = NR(1.2, 1.8), size = 0.5, grow = 1.5, speed = NR(0.3, 0.6), accel = V(0, 0.6, 0), color = cs(rgb(90, 255, 150)), alpha = 0.6 },
		},
		burst = {
			{ tex = "vfx_vortex", alt = "vfx_ring", amount = 1, life = NR(0.9, 0.9), size = 2.5, grow = 2.5, flat = true, spin = NR(200, 260), at = "feet", color = cs(rgb(90, 255, 150), rgb(255, 236, 160)), alpha = 0.15 },
			{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 14, life = NR(0.6, 1), size = 0.4, speed = NR(2, 4), drag = 2, accel = V(0, 4, 0), color = cs(WHITE, rgb(90, 255, 150)) },
			{ tex = "vfx_star4", amount = 16, life = NR(0.6, 1), size = 0.45, speed = NR(5, 9), drag = 4, color = cs(WHITE, rgb(255, 236, 160)) },
		},
	}

	-- Section 10, Day 17 wave 2: paste into src/client/Pets/PetStyles.luau under the matching rarity headings.
	-- Handles driven (all exist in the built sculpts): LureAngler Jaw, FinL/FinR (wing role), Tail (it has no Head: the
	-- face is on Body; the Lure sways by its own Motion); GravitonHippo Head, EarL/EarR, Tail, Ring (spin: the gold ring and
	-- its two moons); VortexOctopus Tentacle1..8 (limb; no Head, the face is on Body); SingularitySerpent Head, Tail
	-- (Tail2/Tail3 hang under it and swish by their Motion); UmbraRaven Head, WingL/WingR, Tail, Halo (spin);
	-- QuasarPangolin Head, Tail, WingL/WingR (the light wings), Halo (spin); SpiralNautilus Head, Tentacle1..6 (limb);
	-- VoidKitsune Head, EarL/EarR, Tail (the middle three tails; TailL/TailR swish by their Motion), Core (spin: the black
	-- orb and its gold ring). Leg parts are LegFL.. / LegL.. (no ROLE), so legsP is not used. SpiralNautilus's Star has no
	-- ROLE: it circles by its own "orbit" Motion only.

	-- Epic ---------------------------------------------------------------------------------------------------------------

	S.LureAngler = { -- a slow hover-bob with fluttering fins, a swishing tail and a gulp of the jaw now and then; trick: opens wide under the lure, then a big chomp in a burst of bubbles
		tier = 4,
		trick = "lure chomp",
		dur = 1.6,
		burstAt = 0.5,
		idle = function(h: Data, t: number, a: number): CFrame
			h.jaw += (0.04 + 0.2 * pulse(t + 0.4, 3.1, 0.5)) * a
			h.wingR += 0.15 * math.sin(t * 5) * a
			h.tailY += 0.3 * math.sin(t * 2) * a
			return CFrame.new(0, h.h * 0.03 * math.sin(t * 1.3) * a, 0)
				* CFrame.Angles(0.03 * math.sin(t * 1.3) * a, 0, 0.04 * math.sin(t * 0.9) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local open = smooth(seg(u, 0, 0.4)) * (1 - smooth(seg(u, 0.45, 0.55)))
			local chomp = bell(seg(u, 0.45, 0.75))
			h.jaw += 0.5 * open
			h.wingR += 0.3 * math.sin(u * 40) * bell(u)
			h.tailY += 0.5 * math.sin(u * 30) * bell(u)
			return CFrame.new(0, h.h * 0.06 * open, -h.h * 0.15 * chomp) * CFrame.Angles(0.1 * open - 0.12 * chomp, 0, 0)
		end,
		aura = {
			{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.5, life = NR(1.2, 1.8), size = 0.24, grow = 1.3, speed = NR(0.3, 0.6), accel = V(0, 0.5, 0), color = cs(WHITE, rgb(255, 196, 150)), alpha = 0.3 },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(1, 1.5), size = 0.24, color = cs(WHITE, rgb(255, 226, 110)) },
		},
		burst = {
			{ tex = "vfx_bubble", alt = "vfx_glow", amount = 14, life = NR(0.6, 1.1), size = 0.35, grow = 1.4, speed = NR(2, 4), drag = 2, accel = V(0, 3, 0), color = cs(WHITE, rgb(255, 196, 150)), alpha = 0.25 },
			{ tex = "vfx_star4", amount = 8, life = NR(0.5, 0.9), size = 0.35, speed = NR(4, 7), drag = 4, color = cs(WHITE, rgb(255, 226, 110)) },
			{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.2, grow = 3.5, flat = true, at = "feet", color = cs(rgb(236, 120, 56)), alpha = 0.25 },
		},
	}

	S.GravitonHippo = { -- a heavy slow sway with chewing nods, ear flicks and a wagging tail, the ring and its moons always circling; trick: a hop that lands in a gravity thump
		tier = 4,
		trick = "gravity thump",
		dur = 1.7,
		burstAt = 0.62,
		idle = function(h: Data, t: number, a: number): CFrame
			h.spin += (0.9 * t) % PI2
			h.earR += 0.3 * pulse(t + 0.5, 2.4, 0.2) * a
			h.tailY += 0.4 * math.sin(t * 6) * pulse(t, 3.3, 0.9) * a
			h.headP += 0.05 * math.sin(t * 3.5) * pulse(t + 1.2, 4, 1.4) * a
			h.headY += 0.2 * steps(t, 2.6, OWL_LOOK, 0.4) * a
			return CFrame.Angles(0, 0, 0.035 * math.sin(t * 1.1) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local crouch = bell(seg(u, 0, 0.2)) + bell(seg(u, 0.62, 0.78))
			local hop = arc(seg(u, 0.18, 0.62))
			h.spin += 14 * bell(u)
			h.headP += 0.25 * hop - 0.2 * bell(seg(u, 0.62, 0.78))
			h.earR += 0.5 * hop
			h.tailY += 0.5 * math.sin(u * 30) * hop
			return CFrame.new(0, h.h * (0.35 * hop - 0.05 * crouch), 0) * CFrame.Angles(0.08 * hop, 0, 0)
		end,
		aura = {
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(1, 1.5), size = 0.24, color = cs(WHITE, rgb(255, 184, 64)) },
			{ tex = "vfx_glow", amount = 0.2, life = NR(1.2, 1.8), size = 0.45, grow = 1.4, speed = NR(0.1, 0.3), color = cs(rgb(220, 226, 246)), alpha = 0.6 },
		},
		burst = {
			{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.5, 0.5), size = 1.5, grow = 4, flat = true, at = "feet", color = cs(rgb(255, 184, 64)), alpha = 0.15 },
			{ tex = "vfx_dust", alt = "vfx_glow", amount = 8, life = NR(0.5, 0.8), size = 0.6, grow = 1.6, speed = NR(3, 5), spread = Vector2.new(80, 80), drag = 5, at = "feet", color = cs(rgb(230, 234, 246)), alpha = 0.35, light = 0.3 },
			{ tex = "vfx_star4", amount = 10, life = NR(0.5, 0.9), size = 0.4, speed = NR(4, 7), drag = 4, color = cs(WHITE, rgb(255, 184, 64)) },
		},
	}

	-- Legendary ----------------------------------------------------------------------------------------------------------

	S.VortexOctopus = { -- a slow hover with the spiral arms rippling and a lazy turn; trick: rises and whirls twice like a galaxy
		tier = 5,
		trick = "galaxy whirl",
		dur = 2.0,
		burstAt = 0.4,
		idle = function(h: Data, t: number, a: number): CFrame
			h.limb += (0.08 + 0.06 * math.sin(t * 0.9)) * a
			return CFrame.new(0, h.h * 0.04 * math.sin(t * 1.2) * a, 0)
				* CFrame.Angles(0, 0.25 * math.sin(t * 0.35) * a, 0.03 * math.sin(t * 1.2) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local up = smooth(seg(u, 0, 0.3)) * (1 - smooth(seg(u, 0.75, 1)))
			h.limb += 0.3 * bell(u)
			return CFrame.new(0, h.h * 0.2 * up, 0) * CFrame.Angles(0, smooth(seg(u, 0.1, 0.85)) * PI2 * 2, 0)
		end,
		aura = {
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.5), size = 0.26, color = cs(WHITE, rgb(255, 236, 150)) },
			{ tex = "vfx_nebula", alt = "vfx_glow", amount = 0.3, life = NR(1.8, 2.6), size = 0.7, grow = 1.4, speed = NR(0.1, 0.3), spin = NR(-20, 20), color = cs(rgb(124, 76, 232), rgb(255, 120, 210)), alpha = 0.55 },
		},
		burst = {
			{ tex = "vfx_vortex", alt = "vfx_ring", amount = 1, life = NR(0.9, 0.9), size = 2.5, grow = 3, flat = true, spin = NR(180, 240), at = "feet", color = cs(rgb(124, 76, 232), rgb(255, 120, 210)), alpha = 0.15 },
			{ tex = "vfx_star4", amount = 14, life = NR(0.6, 1), size = 0.4, speed = NR(5, 8), drag = 4, color = cs(WHITE, rgb(255, 236, 150)) },
			{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 10, life = NR(0.6, 1), size = 0.35, speed = NR(2, 4), drag = 2, accel = V(0, 3, 0), color = cs(WHITE, rgb(255, 120, 210)) },
		},
	}

	-- Mythic -------------------------------------------------------------------------------------------------------------

	S.SingularitySerpent = { -- a swaying coil with slow glances and a swishing tail round its black hole; trick: rears up and whirls once while the event horizon flares
		tier = 6,
		trick = "event horizon",
		dur = 2.0,
		burstAt = 0.45,
		idle = function(h: Data, t: number, a: number): CFrame
			h.tailY += 0.35 * math.sin(t * 1.8) * a
			h.headY += 0.3 * steps(t, 2.2, OWL_LOOK, 0.35) * a
			h.headR += 0.1 * math.sin(t * 1.1) * a
			h.headP += 0.05 * math.sin(t * 2.2) * a
			return CFrame.new(0, h.h * 0.03 * math.sin(t * 1.3) * a, 0) * about(h.h * 0.3, 0, 0, 0, 0.04 * math.sin(t * 1.1) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local rear = smooth(seg(u, 0, 0.3)) * (1 - smooth(seg(u, 0.8, 1)))
			h.headP += 0.3 * rear
			h.tailY += 0.6 * math.sin(u * 30) * rear
			return CFrame.new(0, h.h * 0.15 * rear, 0) * CFrame.Angles(0, smooth(seg(u, 0.25, 0.8)) * PI2, 0)
		end,
		aura = {
			{ tex = "vfx_nebula", alt = "vfx_glow", amount = 0.3, life = NR(1.8, 2.6), size = 0.7, grow = 1.4, speed = NR(0.1, 0.3), spin = NR(-20, 20), color = cs(rgb(150, 90, 255), rgb(60, 40, 120)), alpha = 0.55 },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(1, 1.5), size = 0.26, color = cs(WHITE, rgb(255, 222, 120)) },
			{ tex = "vfx_spark", amount = 0.35, life = NR(0.3, 0.6), size = 0.22, speed = NR(0, 0.3), color = cs(WHITE, rgb(150, 90, 255)) },
		},
		burst = {
			{ tex = "vfx_vortex", alt = "vfx_ring", amount = 1, life = NR(0.9, 0.9), size = 2.5, grow = 2.5, flat = true, spin = NR(200, 260), at = "feet", color = cs(rgb(150, 90, 255), rgb(255, 222, 120)), alpha = 0.15 },
			{ tex = "vfx_spark", amount = 18, life = NR(0.3, 0.6), size = 0.32, speed = NR(6, 9), drag = 5, color = cs(WHITE, rgb(150, 90, 255)) },
			{ tex = "vfx_star4", amount = 12, life = NR(0.6, 1), size = 0.4, speed = NR(4, 7), drag = 4, color = cs(WHITE, rgb(255, 222, 120)) },
		},
	}

	-- Sacred -------------------------------------------------------------------------------------------------------------

	S.UmbraRaven = { -- a still perch with sharp head turns and curious tilts, wings shifting and the halo turning; trick: spreads its wings and hops up, shedding feathers and loose cubes
		tier = 7,
		trick = "umbra scatter",
		dur = 1.8,
		burstAt = 0.5,
		idle = function(h: Data, t: number, a: number): CFrame
			h.spin += (1.0 * t) % PI2
			h.wingR += 0.08 * math.sin(t * 2.4) * a
			h.tailY += 0.15 * math.sin(t * 1.3) * a
			h.headY += 0.45 * steps(t, 2.0, OWL_LOOK, 0.15) * a
			h.headR += 0.15 * pulse(t + 1.1, 3.7, 0.5) * a
			return CFrame.new(0, h.h * 0.015 * math.abs(math.sin(t * 1.2)) * a, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local spread = smooth(seg(u, 0, 0.3)) * (1 - smooth(seg(u, 0.8, 1)))
			local hop = arc(seg(u, 0.3, 0.7))
			h.wingR += 0.5 * spread + 0.5 * math.sin(u * 28) * hop
			h.headP += 0.2 * spread
			h.tailP += 0.3 * spread
			h.spin += 12 * bell(u)
			return CFrame.new(0, h.h * 0.3 * hop, 0)
		end,
		aura = {
			{ tex = "vfx_shard", alt = "vfx_star4", amount = 0.3, life = NR(1.2, 1.8), size = 0.2, speed = NR(0.2, 0.5), accel = V(0, -0.4, 0), spin = NR(-60, 60), color = cs(rgb(110, 70, 220), rgb(34, 28, 58)) },
			{ tex = "vfx_feather", amount = 0.25, life = NR(1.6, 2.2), size = 0.3, speed = NR(0.2, 0.5), accel = V(0, -0.5, 0), spin = NR(-90, 90), color = cs(rgb(110, 70, 220), rgb(34, 28, 58)), light = 0.4 },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(1, 1.5), size = 0.26, color = cs(WHITE, rgb(255, 190, 70)) },
		},
		burst = {
			{ tex = "vfx_feather", alt = "vfx_streak", amount = 8, life = NR(0.9, 1.4), size = 0.4, speed = NR(3, 5), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(rgb(110, 70, 220), rgb(34, 28, 58)), light = 0.4 },
			{ tex = "vfx_shard", alt = "vfx_star4", amount = 12, life = NR(0.5, 0.9), size = 0.3, speed = NR(4, 7), drag = 4, spin = NR(-200, 200), color = cs(rgb(150, 110, 255), rgb(110, 70, 220)) },
			{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(255, 190, 70)), alpha = 0.25 },
		},
	}

	-- Divine -------------------------------------------------------------------------------------------------------------

	S.QuasarPangolin = { -- a waddling sniff with head turns, a slow tail wag, light wings fluttering and the halo turning; trick: curls into a ball, rolls over once and unrolls with a flash of light
		tier = 8,
		trick = "quasar curl",
		dur = 2.0,
		burstAt = 0.75,
		idle = function(h: Data, t: number, a: number): CFrame
			h.spin += (1.0 * t) % PI2
			h.tailY += 0.25 * math.sin(t * 1.2) * a
			h.wingR += 0.1 * math.sin(t * 3) * a
			h.headP += 0.08 * math.sin(t * 9) * pulse(t + 0.6, 3.1, 0.8) * a
			h.headY += 0.3 * steps(t, 2.4, OWL_LOOK, 0.3) * a
			return CFrame.Angles(0, 0, 0.03 * math.sin(t * 1.2) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local curl = smooth(seg(u, 0, 0.25)) * (1 - smooth(seg(u, 0.75, 0.95)))
			h.headP -= 0.5 * curl
			h.tailP += 0.6 * curl
			h.wingR += 0.5 * bell(seg(u, 0.7, 1))
			h.spin += 12 * bell(u)
			return CFrame.new(0, h.h * 0.12 * curl, 0) * about(h.h * 0.35, 0, -smooth(seg(u, 0.2, 0.75)) * PI2, 0, 0)
		end,
		aura = {
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.5), size = 0.26, color = cs(WHITE, rgb(255, 236, 150)) },
			{ tex = "vfx_feather", amount = 0.3, life = NR(1.6, 2.2), size = 0.3, speed = NR(0.2, 0.5), accel = V(0, -0.5, 0), spin = NR(-90, 90), color = cs(WHITE, rgb(214, 232, 255)), light = 0.4 },
			{ tex = "vfx_glow", amount = 0.2, life = NR(1.2, 1.8), size = 0.5, grow = 1.5, speed = NR(0.3, 0.6), accel = V(0, 0.6, 0), color = cs(rgb(150, 200, 255)), alpha = 0.6 },
		},
		burst = {
			{ tex = "vfx_wisp", alt = "vfx_streak", amount = 8, life = NR(0.4, 0.7), size = 0.6, grow = 0.5, speed = NR(6, 10), spread = Vector2.new(25, 25), drag = 4, color = cs(rgb(255, 250, 220), rgb(255, 236, 150)), alpha = 0.25 },
			{ tex = "vfx_feather", alt = "vfx_streak", amount = 6, life = NR(0.9, 1.4), size = 0.4, speed = NR(3, 5), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(WHITE, rgb(214, 232, 255)), light = 0.4 },
			{ tex = "vfx_star4", amount = 14, life = NR(0.6, 1), size = 0.4, speed = NR(5, 9), drag = 4, color = cs(WHITE, rgb(255, 236, 150)) },
			{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(150, 200, 255)), alpha = 0.25 },
		},
	}

	-- Celestial ----------------------------------------------------------------------------------------------------------

	S.SpiralNautilus = { -- a gentle hover with the face tentacles waving and slow looks, the star circling; trick: squeezes, then jets back and up in a trail of bubbles and stars
		tier = 9,
		trick = "galaxy jet",
		dur = 1.8,
		burstAt = 0.22,
		idle = function(h: Data, t: number, a: number): CFrame
			h.limb += (0.15 + 0.1 * math.sin(t * 1.6)) * a
			h.headP += 0.05 * math.sin(t * 1.6) * a
			h.headY += 0.2 * steps(t, 2.8, OWL_LOOK, 0.4) * a
			return CFrame.new(0, h.h * 0.04 * math.sin(t * 1.0) * a, 0) * CFrame.Angles(0.04 * math.sin(t * 1.0 + 0.5) * a, 0, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local jet = bell(seg(u, 0.2, 0.7))
			local squeeze = bell(seg(u, 0, 0.2))
			h.limb += 0.5 * bell(u)
			h.headP += 0.2 * squeeze
			return CFrame.new(0, h.h * (0.2 * jet - 0.03 * squeeze), h.h * 0.35 * jet) * CFrame.Angles(-0.15 * jet, 0, 0)
		end,
		aura = {
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.6), size = 0.28, color = cs(WHITE, rgb(255, 226, 120)) },
			{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.4, life = NR(1.2, 1.8), size = 0.24, grow = 1.3, speed = NR(0.3, 0.6), accel = V(0, 0.5, 0), color = cs(WHITE, rgb(255, 200, 160)), alpha = 0.3 },
			{ tex = "vfx_nebula", alt = "vfx_glow", amount = 0.25, life = NR(1.8, 2.6), size = 0.7, grow = 1.4, speed = NR(0.1, 0.3), spin = NR(-20, 20), color = cs(rgb(255, 168, 110), rgb(255, 226, 120)), alpha = 0.55 },
		},
		burst = {
			{ tex = "vfx_bubble", alt = "vfx_glow", amount = 16, life = NR(0.7, 1.1), size = 0.35, grow = 1.4, speed = NR(3, 6), drag = 4, accel = V(0, 1, 0), color = cs(WHITE, rgb(255, 200, 160)), alpha = 0.25 },
			{ tex = "vfx_star4", amount = 16, life = NR(0.6, 1), size = 0.45, speed = NR(5, 9), drag = 4, color = cs(WHITE, rgb(255, 226, 120)) },
			{ tex = "vfx_vortex", alt = "vfx_ring", amount = 1, life = NR(0.9, 0.9), size = 2.5, grow = 2.5, flat = true, spin = NR(200, 260), at = "feet", color = cs(rgb(255, 168, 110), rgb(255, 226, 120)), alpha = 0.15 },
		},
	}

	-- Secret -------------------------------------------------------------------------------------------------------------

	S.VoidKitsune = { -- a poised stand with ear flicks, sly head tilts, the tails swaying and the void orb always turning; trick: flares all nine tails and leaps into a spin in a burst of ultraviolet fox-fire
		tier = 13,
		trick = "nine-tail flare",
		dur = 2.0,
		burstAt = 0.42,
		idle = function(h: Data, t: number, a: number): CFrame
			h.spin += (1.4 * t) % PI2
			h.tailY += 0.3 * math.sin(t * 1.5) * a
			h.tailP += 0.1 * math.sin(t * 0.9) * a
			h.earR += 0.3 * pulse(t + 0.4, 2.9, 0.18) * a
			h.headY += 0.35 * steps(t, 2.1, OWL_LOOK, 0.25) * a
			h.headR += 0.12 * pulse(t + 1.5, 4.3, 0.7) * a
			return CFrame.new(0, h.h * 0.01 * math.sin(t * 2.2) * a, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local crouch = bell(seg(u, 0, 0.2))
			local hop = arc(seg(u, 0.2, 0.65))
			local fan = smooth(seg(u, 0.1, 0.35)) * (1 - smooth(seg(u, 0.8, 1)))
			h.tailP += 0.4 * fan
			h.tailY += 0.5 * math.sin(u * 24) * fan
			h.earR += 0.5 * fan
			h.headP += 0.25 * hop
			h.spin += 20 * bell(u)
			return CFrame.new(0, h.h * (0.4 * hop - 0.05 * crouch), 0) * CFrame.Angles(0, smooth(seg(u, 0.2, 0.65)) * PI2, 0)
		end,
		aura = {
			{ tex = "vfx_flame_fb", alt = "vfx_glow", book = "loop", amount = 0.4, life = NR(0.5, 0.8), size = 0.45, grow = 0.4, speed = NR(0.6, 1.1), accel = V(0, 1.5, 0), color = cs(rgb(220, 190, 255), rgb(150, 90, 255)), alpha = 0.2 },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.6), size = 0.28, color = cs(WHITE, rgb(255, 200, 80)) },
			{ tex = "vfx_nebula", alt = "vfx_glow", amount = 0.25, life = NR(1.8, 2.6), size = 0.7, grow = 1.4, speed = NR(0.1, 0.3), spin = NR(-20, 20), color = cs(rgb(150, 90, 255), rgb(40, 30, 70)), alpha = 0.55 },
		},
		burst = {
			{ tex = "vfx_burst_fb", alt = "vfx_glow", book = "once", amount = 1, life = NR(0.5, 0.6), size = 1.8, grow = 1.4, color = cs(rgb(220, 190, 255), rgb(150, 90, 255)), alpha = 0.15 },
			{ tex = "vfx_flame_fb", alt = "vfx_glow", book = "loop", amount = 12, life = NR(0.5, 0.9), size = 0.6, grow = 0.4, speed = NR(4, 7), drag = 4, accel = V(0, 2, 0), color = cs(rgb(220, 190, 255), rgb(150, 90, 255)), alpha = 0.2 },
			{ tex = "vfx_star4", amount = 16, life = NR(0.6, 1), size = 0.45, speed = NR(5, 9), drag = 4, color = cs(WHITE, rgb(255, 200, 80)) },
			{ tex = "vfx_vortex", alt = "vfx_ring", amount = 1, life = NR(0.9, 0.9), size = 2.5, grow = 3, flat = true, spin = NR(180, 240), at = "feet", color = cs(rgb(150, 90, 255), rgb(255, 200, 80)), alpha = 0.15 },
		},
	}

	-- Section 11 (Mount Olympus), Day 17 wave 2: paste into src/client/Pets/PetStyles.luau under the matching rarity headings.
	-- Handles driven (all exist in the built sculpts, tools/art/pets11/s11.py): AmbrosiaBee Head, EarL/EarR (antennae),
	-- WingL/WingR (Amphora has no ROLE: it hangs on its own "sway" Motion); HeraldRooster Head, WingL/WingR, Tail;
	-- HalcyonKingfisher Head, WingL/WingR, Tail; HerculesBeetle Head (with both horns); HopliteBoar Head, EarL/EarR, Tail,
	-- Halo (spin); ZeusEagle Head, WingL/WingR, Tail, Halo (spin); OracleDolphin Head, FinL/FinR (wingR), Tail (its Star has
	-- no ROLE: "orbit" Motion only); MarbleCerberus Head, Tail (HeadL/HeadR have no ROLE: they nod by their own Motion).
	-- Leg parts are LegFL.. / LegL.. (no ROLE), so legsP is not used.

	-- Epic ---------------------------------------------------------------------------------------------------------------

	S.AmbrosiaBee = { -- a buzzing hover with a blur of wings, antennae twitching and the amphora swinging below; trick: a honey loop that spills nectar
		tier = 4,
		trick = "nectar loop",
		dur = 1.8,
		burstAt = 0.55,
		idle = function(h: Data, t: number, a: number): CFrame
			h.wingR += 0.35 * math.sin(t * 40) * a
			h.earR += (0.08 * math.sin(t * 2.3) + 0.3 * pulse(t, 2.9, 0.25)) * a
			h.headP += 0.06 * math.sin(t * 1.1) * a
			return CFrame.new(h.h * 0.03 * math.sin(t * 0.9) * a, h.h * 0.05 * math.sin(t * 1.8) * a, 0) * CFrame.Angles(0, 0, 0.05 * math.sin(t * 0.9) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local e = bell(u)
			h.wingR += 0.5 * math.sin(u * 160) * e
			h.earR += 0.4 * e
			h.headP += 0.2 * e
			return CFrame.new(0, h.h * 0.45 * arc(seg(u, 0.05, 0.95)), 0) * about(h.h * 0.5, 0, -smooth(seg(u, 0.15, 0.8)) * PI2, 0, 0)
		end,
		aura = {
			{ tex = "vfx_glow", alt = "vfx_spark", amount = 0.35, life = NR(0.8, 1.2), size = 0.18, speed = NR(0, 0.2), accel = V(0, -2, 0), color = cs(rgb(255, 236, 140), rgb(255, 200, 60)), alpha = 0.2, light = 0.6 },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.3, life = NR(1, 1.5), size = 0.22, color = cs(WHITE, rgb(255, 214, 90)) },
		},
		burst = {
			{ tex = "vfx_glow", alt = "vfx_spark", amount = 12, life = NR(0.6, 1), size = 0.3, speed = NR(2, 4), drag = 2, accel = V(0, -5, 0), color = cs(rgb(255, 236, 140), rgb(255, 190, 40)), alpha = 0.15, light = 0.6 },
			{ tex = "vfx_spark", amount = 10, life = NR(0.4, 0.7), size = 0.3, speed = NR(4, 7), drag = 3, color = cs(WHITE, rgb(255, 214, 90)) },
			{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.2, grow = 3.5, flat = true, at = "feet", color = cs(rgb(255, 214, 90)), alpha = 0.25 },
		},
	}

	S.HeraldRooster = { -- a proud strut, head bobbing and the sickle plume swaying; trick: rears up, flaps and crows the dawn
		tier = 4,
		trick = "dawn crow",
		dur = 1.9,
		burstAt = 0.5,
		idle = function(h: Data, t: number, a: number): CFrame
			local w = t * 2.2
			h.headP += (0.08 * math.sin(w * 2) - 0.12 * pulse(t, 3.7, 0.35)) * a
			h.tailY += 0.15 * math.sin(t * 0.9) * a
			h.wingR += 0.25 * pulse(t + 1.3, 4.3, 0.4) * a
			return CFrame.new(0, h.h * 0.015 * math.abs(math.sin(w)) * a, 0) * CFrame.Angles(0, 0, 0.03 * math.sin(w) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local rear = smooth(seg(u, 0, 0.3)) * (1 - smooth(seg(u, 0.8, 1)))
			local crow = bell(seg(u, 0.35, 0.8))
			h.wingR += (0.6 + 0.4 * math.sin(u * 40)) * rear
			h.headP += 0.5 * crow
			h.tailP += 0.3 * rear
			return CFrame.new(0, h.h * 0.12 * rear, 0) * about(0, 0, -0.25 * rear, 0, 0)
		end,
		aura = {
			{ tex = "vfx_feather", amount = 0.2, life = NR(1.6, 2.2), size = 0.24, speed = NR(0.2, 0.5), accel = V(0, -0.5, 0), spin = NR(-90, 90), color = cs(rgb(255, 214, 90), rgb(226, 88, 58)), light = 0.3 },
			{ tex = "vfx_spark", alt = "vfx_star4", amount = 0.3, life = NR(0.8, 1.2), size = 0.2, speed = NR(0.3, 0.6), accel = V(0, 0.6, 0), color = cs(rgb(255, 240, 170), rgb(255, 180, 60)) },
		},
		burst = {
			{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.5, 0.5), size = 1.5, grow = 4, at = "head", color = cs(rgb(255, 230, 140)), alpha = 0.15 },
			{ tex = "vfx_feather", amount = 6, life = NR(0.9, 1.4), size = 0.35, grow = 0.8, speed = NR(2, 4), drag = 3, accel = V(0, -2, 0), spin = NR(-120, 120), color = cs(rgb(255, 214, 90), rgb(250, 250, 245)), light = 0.4 },
			{ tex = "vfx_star4", amount = 10, life = NR(0.5, 0.9), size = 0.35, speed = NR(4, 7), drag = 3, at = "head", color = cs(WHITE, rgb(255, 180, 60)) },
		},
	}

	-- Legendary ----------------------------------------------------------------------------------------------------------

	S.HalcyonKingfisher = { -- perched still with quick head turns and tail flicks; trick: a dagger dive into a splash of calm sea
		tier = 5,
		trick = "halcyon dive",
		dur = 1.8,
		burstAt = 0.55,
		idle = function(h: Data, t: number, a: number): CFrame
			h.headY += 0.45 * steps(t, 1.7, { 0, 0.6, 0, -0.6 }, 0.12) * a
			h.headP -= 0.1 * pulse(t + 0.8, 3.4, 0.4) * a
			h.tailP += 0.3 * pulse(t, 2.3, 0.2) * a
			h.wingR += 0.05 * math.sin(t * 1.5) * a
			return CFrame.new(0, h.h * 0.015 * math.sin(t * 1.5) * a, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local up = arc(seg(u, 0, 0.45))
			local dive = smooth(seg(u, 0.3, 0.55)) * (1 - smooth(seg(u, 0.7, 1)))
			h.wingR += 0.9 * up - 0.4 * dive
			h.headP -= 0.4 * dive
			h.tailP += 0.4 * dive
			return CFrame.new(0, h.h * (0.5 * up - 0.1 * dive), 0) * about(h.h * 0.5, 0, 0.7 * dive, 0, 0)
		end,
		aura = {
			{ tex = "vfx_raindrop", alt = "vfx_glow", amount = 0.3, life = NR(0.8, 1.2), size = 0.2, speed = NR(0, 0.3), accel = V(0, -2, 0), color = cs(rgb(200, 250, 255), rgb(40, 196, 230)), alpha = 0.2 },
			{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.3, life = NR(1.4, 2), size = 0.2, grow = 1.3, speed = NR(0.2, 0.5), accel = V(0, 0.5, 0), color = cs(WHITE, rgb(120, 230, 240)), alpha = 0.3 },
		},
		burst = {
			{ tex = "vfx_raindrop", alt = "vfx_glow", amount = 14, life = NR(0.5, 0.9), size = 0.3, speed = NR(4, 7), spread = Vector2.new(50, 50), drag = 2, accel = V(0, -10, 0), at = "feet", color = cs(WHITE, rgb(40, 196, 230)), alpha = 0.15 },
			{ tex = "vfx_ring", amount = 2, life = NR(0.5, 0.8), size = 1.2, grow = 4, flat = true, at = "feet", color = cs(rgb(150, 240, 255)), alpha = 0.25 },
			{ tex = "vfx_bubble", alt = "vfx_glow", amount = 8, life = NR(0.6, 1.1), size = 0.3, grow = 1.4, speed = NR(1.5, 3), drag = 2, accel = V(0, 3, 0), color = cs(WHITE, rgb(255, 150, 70)), alpha = 0.25 },
		},
	}

	-- Mythic -------------------------------------------------------------------------------------------------------------

	S.HerculesBeetle = { -- a heavy plod, horns dipping and the broken column rocking on its back; trick: rears up and lifts the column to the sky
		tier = 6,
		trick = "labour of strength",
		dur = 2.1,
		burstAt = 0.6,
		idle = function(h: Data, t: number, a: number): CFrame
			local w = t * 1.6
			h.headP += (0.06 * math.sin(w) - 0.15 * pulse(t, 4.1, 0.5)) * a
			h.headY += 0.08 * math.sin(t * 0.7) * a
			return CFrame.new(0, h.h * 0.01 * math.abs(math.sin(w)) * a, 0) * CFrame.Angles(0, 0, 0.025 * math.sin(w) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local rear = smooth(seg(u, 0.05, 0.45)) * (1 - smooth(seg(u, 0.75, 1)))
			local slam = bell(seg(u, 0.55, 0.75))
			h.headP += 0.45 * rear - 0.3 * slam
			return CFrame.new(0, h.h * 0.08 * rear, 0) * about(0, h.len * 0.3, -0.45 * rear + 0.08 * slam, 0, 0)
		end,
		aura = {
			{ tex = "vfx_dust", alt = "vfx_glow", amount = 0.3, life = NR(1.2, 1.8), size = 0.6, grow = 1.5, speed = NR(0.3, 0.6), spread = Vector2.new(80, 80), drag = 1, at = "feet", color = cs(rgb(240, 232, 210), rgb(206, 196, 84)), alpha = 0.6, light = 0 },
			{ tex = "vfx_spark", alt = "vfx_star4", amount = 0.3, life = NR(0.8, 1.2), size = 0.22, speed = NR(0.2, 0.5), accel = V(0, 0.5, 0), color = cs(rgb(255, 240, 200), rgb(255, 206, 70)) },
		},
		burst = {
			{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.5, 0.5), size = 1.8, grow = 4, flat = true, at = "feet", color = cs(rgb(255, 240, 200)), alpha = 0.15 },
			{ tex = "vfx_dust", alt = "vfx_glow", amount = 8, life = NR(0.5, 0.9), size = 0.7, grow = 1.6, speed = NR(3, 5), spread = Vector2.new(80, 80), drag = 5, at = "feet", color = cs(rgb(240, 232, 210)), alpha = 0.35, light = 0.3 },
			{ tex = "vfx_shard", alt = "vfx_star4", amount = 10, life = NR(0.5, 0.9), size = 0.3, speed = NR(4, 7), drag = 4, accel = V(0, -6, 0), spin = NR(-200, 200), color = cs(rgb(250, 246, 236), rgb(255, 206, 70)) },
		},
	}

	-- Sacred -------------------------------------------------------------------------------------------------------------

	S.HopliteBoar = { -- a soldier's march with the head held high, ears flicking and the halo turning; trick: lowers the helmet and charges
		tier = 7,
		trick = "phalanx charge",
		dur = 2,
		burstAt = 0.55,
		idle = function(h: Data, t: number, a: number): CFrame
			local w = t * 2
			h.headP += 0.05 * math.sin(w) * a
			h.earR += 0.3 * pulse(t, 3.3, 0.25) * a
			h.tailY += 0.4 * math.sin(t * 5) * pulse(t + 1, 4.7, 1) * a
			h.spin += (0.7 * t) % PI2
			return CFrame.new(0, h.h * 0.012 * math.abs(math.sin(w)) * a, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local low = smooth(seg(u, 0, 0.3)) * (1 - smooth(seg(u, 0.8, 1)))
			local dash = smooth(seg(u, 0.3, 0.55)) * (1 - smooth(seg(u, 0.6, 0.95)))
			h.headP -= 0.35 * low
			h.earR -= 0.3 * low
			h.tailP += 0.4 * low
			h.spin += 6 * bell(u)
			return CFrame.new(0, h.h * 0.02 * math.abs(math.sin(u * 30)) * dash, -h.len * 0.5 * dash) * about(0, 0, 0.1 * low, 0, 0)
		end,
		aura = {
			{ tex = "vfx_spark", alt = "vfx_star4", amount = 0.4, life = NR(0.8, 1.2), size = 0.22, speed = NR(0.3, 0.6), accel = V(0, 0.6, 0), color = cs(rgb(255, 240, 170), rgb(255, 206, 70)) },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.3, life = NR(1, 1.5), size = 0.25, at = "head", color = cs(WHITE, rgb(70, 160, 255)) },
		},
		burst = {
			{ tex = "vfx_dust", alt = "vfx_glow", amount = 8, life = NR(0.5, 0.8), size = 0.6, grow = 1.6, speed = NR(3, 5), spread = Vector2.new(80, 80), drag = 5, at = "feet", color = cs(rgb(214, 112, 62), rgb(160, 120, 100)), alpha = 0.35, light = 0.3 },
			{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.5, 0.5), size = 1.5, grow = 4, at = "head", color = cs(rgb(255, 214, 120)), alpha = 0.15 },
			{ tex = "vfx_star4", amount = 12, life = NR(0.5, 0.9), size = 0.4, speed = NR(4, 7), drag = 3, color = cs(rgb(255, 236, 150), rgb(70, 160, 255)) },
		},
	}

	-- Divine -------------------------------------------------------------------------------------------------------------

	S.ZeusEagle = { -- wings held wide in a slow soar, a stern head scan and the halo turning; trick: rises, mantles its wings and hurls the bolt
		tier = 8,
		trick = "thunderbolt",
		dur = 2.2,
		burstAt = 0.62,
		idle = function(h: Data, t: number, a: number): CFrame
			h.wingR += 0.18 * math.sin(t * 1.3) * a
			h.headY += 0.4 * steps(t, 2.1, { 0, 0.5, 0, -0.5 }, 0.2) * a
			h.tailY += 0.1 * math.sin(t * 0.8) * a
			h.spin += (0.8 * t) % PI2
			return CFrame.new(0, h.h * 0.04 * math.sin(t * 1.3 - 0.8) * a, 0) * CFrame.Angles(0, 0, 0.05 * math.sin(t * 0.65) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local up = smooth(seg(u, 0, 0.5)) * (1 - smooth(seg(u, 0.8, 1)))
			local hurl = bell(seg(u, 0.55, 0.8))
			h.wingR += 0.9 * up - 0.4 * hurl
			h.headP -= 0.35 * hurl
			h.tailP += 0.3 * up
			h.spin += 8 * bell(u)
			return CFrame.new(0, h.h * 0.5 * up, 0) * about(h.h * 0.5, 0, -0.2 * up + 0.35 * hurl, 0, 0)
		end,
		aura = {
			{ tex = "vfx_lightning_fb", alt = "vfx_spark", book = "random", amount = 0.6, life = NR(0.2, 0.35), size = 0.5, color = cs(rgb(255, 250, 200), rgb(255, 236, 110)) },
			{ tex = "vfx_feather", amount = 0.25, life = NR(1.6, 2.2), size = 0.3, speed = NR(0.2, 0.5), accel = V(0, -0.5, 0), spin = NR(-90, 90), color = cs(rgb(214, 236, 255), rgb(70, 120, 225)), light = 0.3 },
		},
		burst = {
			{ tex = "vfx_lightning_fb", alt = "vfx_spark", book = "random", amount = 10, life = NR(0.2, 0.4), size = 0.9, speed = NR(2, 4), color = cs(WHITE, rgb(255, 236, 110)) },
			{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.55, 0.55), size = 2, grow = 4, flat = true, at = "feet", color = cs(rgb(200, 220, 255)), alpha = 0.15 },
			{ tex = "vfx_feather", alt = "vfx_streak", amount = 6, life = NR(0.9, 1.4), size = 0.4, speed = NR(3, 5), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(rgb(250, 250, 255), rgb(70, 120, 225)), light = 0.4 },
		},
	}

	-- Celestial ----------------------------------------------------------------------------------------------------------

	S.OracleDolphin = { -- a slow porpoising glide, fins sculling and the tail beating under the orbiting star; trick: a leaping somersault through the stars
		tier = 9,
		trick = "oracle leap",
		dur = 2.2,
		burstAt = 0.5,
		idle = function(h: Data, t: number, a: number): CFrame
			local w = t * 1.4
			h.tailP += 0.3 * math.sin(w) * a
			h.wingR += 0.2 * math.sin(w + 1) * a
			h.headP += 0.06 * math.sin(w - 0.5) * a
			return CFrame.new(0, h.h * 0.06 * math.sin(w - 1.2) * a, 0) * about(h.h * 0.5, 0, 0.06 * math.sin(w) * a, 0, 0.03 * math.sin(t * 0.7) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local e = bell(u)
			h.tailP += 0.5 * math.sin(u * 30) * e
			h.wingR += 0.6 * e
			return CFrame.new(0, h.h * 0.7 * arc(seg(u, 0.05, 0.95)), 0) * about(h.h * 0.5, 0, -smooth(seg(u, 0.15, 0.85)) * PI2, 0, 0)
		end,
		aura = {
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.5, life = NR(1, 1.6), size = 0.3, speed = NR(0.2, 0.5), accel = V(0, 0.3, 0), color = cs(WHITE, rgb(255, 214, 90)) },
			{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.35, life = NR(1.4, 2), size = 0.24, grow = 1.3, speed = NR(0.3, 0.6), accel = V(0, 0.6, 0), color = cs(WHITE, rgb(255, 214, 224)), alpha = 0.3 },
			{ tex = "vfx_wisp", alt = "vfx_spark", amount = 0.12, life = NR(1.2, 1.8), size = 0.5, grow = 0.6, speed = NR(0.5, 1), spread = Vector2.new(40, 40), accel = V(0, 0.5, 0), color = cs(rgb(255, 236, 160), rgb(255, 180, 210)), alpha = 0.35 },
		},
		burst = {
			{ tex = "vfx_star4", amount = 20, life = NR(0.6, 1.1), size = 0.45, speed = NR(5, 9), drag = 4, color = cs(WHITE, rgb(255, 214, 90)) },
			{ tex = "vfx_bubble", alt = "vfx_glow", amount = 12, life = NR(0.6, 1.1), size = 0.35, grow = 1.4, speed = NR(2, 4), drag = 2, accel = V(0, 3, 0), color = cs(WHITE, rgb(255, 214, 224)), alpha = 0.25 },
			{ tex = "vfx_ring", amount = 1, life = NR(0.5, 0.5), size = 1.5, grow = 4, flat = true, at = "feet", color = cs(rgb(255, 236, 160)), alpha = 0.2 },
		},
	}

	-- Secret -------------------------------------------------------------------------------------------------------------

	S.MarbleCerberus = { -- three puppy heads bobbing out of step, the bolt tail wagging and sparks in the manes; trick: rears and gives a triple thunder bark
		tier = 13,
		trick = "triple bark",
		dur = 2.2,
		burstAt = 0.6,
		idle = function(h: Data, t: number, a: number): CFrame
			local w = t * 1.8
			h.headP += (0.06 * math.sin(w) + 0.12 * pulse(t, 3.1, 0.3)) * a
			h.headY += 0.15 * math.sin(t * 0.6) * a
			h.tailY += (0.25 + 0.15 * pulse(t, 2.7, 1)) * math.sin(t * 9) * a
			return CFrame.new(0, h.h * 0.015 * math.abs(math.sin(w)) * a, 0) * CFrame.Angles(0, 0, 0.025 * math.sin(w) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local rear = smooth(seg(u, 0.05, 0.35)) * (1 - smooth(seg(u, 0.8, 1)))
			local bark = pulse(u, 0.15, 0.08) * bell(seg(u, 0.4, 0.85))
			h.headP += 0.35 * rear + 0.25 * bark
			h.tailY += 0.6 * math.sin(u * 50) * bell(u)
			h.tailP += 0.4 * rear
			return CFrame.new(0, h.h * (0.1 * rear + 0.04 * bark), 0) * about(0, h.len * 0.3, -0.35 * rear, 0, 0)
		end,
		aura = {
			{ tex = "vfx_lightning_fb", alt = "vfx_spark", book = "random", amount = 0.65, life = NR(0.2, 0.35), size = 0.45, at = "head", color = cs(rgb(220, 250, 255), rgb(80, 170, 255)) },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.6), size = 0.3, speed = NR(0.2, 0.5), accel = V(0, 0.3, 0), color = cs(WHITE, rgb(255, 206, 70)) },
			{ tex = "vfx_wisp", alt = "vfx_spark", amount = 0.15, life = NR(1.2, 1.8), size = 0.6, grow = 0.6, speed = NR(0.5, 1), spread = Vector2.new(40, 40), accel = V(0, 0.5, 0), color = cs(rgb(200, 236, 255), rgb(80, 170, 255)), alpha = 0.35 },
		},
		burst = {
			{ tex = "vfx_lightning_fb", alt = "vfx_spark", book = "random", amount = 12, life = NR(0.2, 0.4), size = 0.9, speed = NR(2, 4), at = "head", color = cs(WHITE, rgb(80, 170, 255)) },
			{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.6, 0.6), size = 2.5, grow = 5, at = "head", color = cs(rgb(150, 210, 255)), alpha = 0.15 },
			{ tex = "vfx_shard", alt = "vfx_star4", amount = 12, life = NR(0.5, 0.9), size = 0.35, speed = NR(4, 7), drag = 4, spin = NR(-200, 200), color = cs(rgb(250, 248, 240), rgb(255, 206, 70)) },
			{ tex = "vfx_star4", amount = 24, life = NR(0.6, 1.1), size = 0.5, speed = NR(6, 11), drag = 4, color = cs(WHITE, rgb(80, 170, 255)) },
		},
	}

	-- Section 12, Day 17 wave 2: paste into src/client/Pets/PetStyles.luau under the matching rarity headings.
	-- Handles driven (all exist in the built sculpts, tools/art/pets11/s12.py): PiscesTwins Tail, FinL/FinR (wingR; Twin
	-- has no ROLE, it circles by its own "orbit" Motion); StarclawCrab EarL/EarR (eye stalks), ArmL/ArmR (claws);
	-- ScorpioScorpion Head, ArmL/ArmR (pincers), Tail; TaurusBull Head, EarL/EarR, Tail, Crown (spin); PolarisBear Head,
	-- EarL/EarR, ArmL/ArmR, Tail, Halo (spin); CapricornSeagoat Head, EarL/EarR, ArmL/ArmR (paddling front legs), Tail,
	-- WingL/WingR (fins of light), Halo (spin); AriesRam Head, EarL/EarR, Tail (its Star has no ROLE: "orbit" Motion
	-- only); ZenithGiraffe Head (with the neck), EarL/EarR, Tail, Crown (the star ring, spin). Leg parts are LegFL.. /
	-- LegL.. (no ROLE), so legsP is not used.

	-- Epic ---------------------------------------------------------------------------------------------------------------

	S.PiscesTwins = { -- a slow figure swim with the forked tail beating and fins paddling while the pink twin circles; trick: a twin spiral up the ribbon of light
		tier = 4,
		trick = "twin spiral",
		dur = 2,
		burstAt = 0.5,
		idle = function(h: Data, t: number, a: number): CFrame
			local w = t * 1.6
			h.tailY += 0.4 * math.sin(w + 1.2) * a
			h.wingR += 0.25 * math.sin(w * 1.5) * a
			return CFrame.new(h.h * 0.04 * math.sin(w - 1.2) * a, h.h * 0.05 * math.sin(w * 0.5) * a, 0) * CFrame.Angles(0, 0.1 * math.sin(w) * a, 0.04 * math.sin(w) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local e = bell(u)
			h.tailY += 0.6 * math.sin(u * 40) * e
			h.wingR += 0.5 * e
			return CFrame.new(0, h.h * 0.6 * arc(seg(u, 0.05, 0.95)), 0) * CFrame.Angles(0, smooth(seg(u, 0.1, 0.9)) * PI2 * 2, 0.15 * math.sin(u * PI2) * e)
		end,
		aura = {
			{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.45, life = NR(1.4, 2), size = 0.26, grow = 1.3, speed = NR(0.3, 0.6), accel = V(0, 0.6, 0), color = cs(WHITE, rgb(120, 230, 220)), alpha = 0.3 },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(1, 1.5), size = 0.24, color = cs(WHITE, rgb(255, 170, 190)) },
		},
		burst = {
			{ tex = "vfx_bubble", alt = "vfx_glow", amount = 12, life = NR(0.6, 1.1), size = 0.35, grow = 1.4, speed = NR(2, 4), drag = 2, accel = V(0, 3, 0), color = cs(WHITE, rgb(120, 230, 220)), alpha = 0.25 },
			{ tex = "vfx_star4", amount = 12, life = NR(0.5, 0.9), size = 0.4, speed = NR(4, 7), drag = 3, color = cs(rgb(255, 240, 170), rgb(255, 170, 190)) },
			{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.2, grow = 3.5, flat = true, at = "feet", color = cs(rgb(255, 240, 170)), alpha = 0.25 },
		},
	}

	S.StarclawCrab = { -- a sideways shuffle with claws clacking open and shut and the eye stalks twitching; trick: a claw-snapping star dance
		tier = 4,
		trick = "star claw dance",
		dur = 1.9,
		burstAt = 0.5,
		idle = function(h: Data, t: number, a: number): CFrame
			local side = math.sin(t * 1.3)
			h.armP += (0.08 + 0.12 * pulse(t, 2.4, 0.3)) * a
			h.armAlt += 0.15 * pulse(t + 1.2, 2.4, 0.3) * a
			h.earR += (0.1 * math.sin(t * 3) + 0.35 * pulse(t + 0.6, 3.1, 0.2)) * a
			return CFrame.new(h.h * 0.04 * side * a, h.h * 0.01 * math.abs(math.sin(t * 5)) * a, 0) * CFrame.Angles(0, 0, 0.03 * side * a)
		end,
		play = function(h: Data, u: number): CFrame
			local up = smooth(seg(u, 0, 0.2)) * (1 - smooth(seg(u, 0.85, 1)))
			local hop = arc(seg(u, 0.4, 0.65))
			h.armP += 0.6 * up
			h.armAlt += 0.5 * math.sin(u * 30) * up
			h.earR += 0.4 * up
			return CFrame.new(h.h * 0.12 * math.sin(u * PI2 * 2) * up, h.h * 0.25 * hop, 0) * CFrame.Angles(0, 0, 0.08 * math.sin(u * PI2 * 2) * up)
		end,
		aura = {
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.5), size = 0.26, color = cs(WHITE, rgb(120, 240, 255)) },
			{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.3, life = NR(1.2, 1.8), size = 0.22, grow = 1.3, speed = NR(0.3, 0.6), accel = V(0, 0.5, 0), color = cs(WHITE, rgb(255, 226, 200)), alpha = 0.3 },
		},
		burst = {
			{ tex = "vfx_star4", amount = 14, life = NR(0.5, 0.9), size = 0.42, speed = NR(5, 8), drag = 4, color = cs(WHITE, rgb(120, 240, 255)) },
			{ tex = "vfx_spark", amount = 12, life = NR(0.3, 0.6), size = 0.3, speed = NR(6, 9), drag = 5, color = cs(WHITE, rgb(255, 108, 86)) },
			{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(120, 240, 255)), alpha = 0.25 },
		},
	}

	-- Legendary ----------------------------------------------------------------------------------------------------------

	S.ScorpioScorpion = { -- a low poised sway: the star tail weaves over its back, pincers pinch, curious head tilts; trick: a star sting strike
		tier = 5,
		trick = "star sting",
		dur = 1.8,
		burstAt = 0.55,
		idle = function(h: Data, t: number, a: number): CFrame
			h.tailY += 0.3 * math.sin(t * 1.4) * a
			h.tailP += 0.1 * math.sin(t * 0.9) * a
			h.armP += 0.1 * pulse(t, 2.2, 0.35) * a
			h.armAlt += 0.12 * math.sin(t * 2.6) * a
			h.headR += 0.12 * math.sin(t * 0.7) * a
			h.headY += 0.15 * steps(t, 1.9, OWL_LOOK, 0.25) * a
			return CFrame.new(h.h * 0.02 * math.sin(t * 1.4) * a, 0, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local coil = smooth(seg(u, 0, 0.4)) * (1 - smooth(seg(u, 0.5, 0.6)))
			local strike = bell(seg(u, 0.5, 0.75))
			h.tailP += 0.5 * coil - 0.7 * strike
			h.armP += 0.4 * coil
			h.headP += 0.2 * coil - 0.15 * strike
			return CFrame.new(0, h.h * 0.04 * coil, -h.h * 0.1 * strike) * about(0, 0, 0.1 * coil - 0.12 * strike, 0, 0)
		end,
		aura = {
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.5), size = 0.26, color = cs(WHITE, rgb(255, 70, 64)) },
			{ tex = "vfx_spark", amount = 0.4, life = NR(0.3, 0.6), size = 0.22, speed = NR(0, 0.3), color = cs(WHITE, rgb(150, 130, 255)) },
		},
		burst = {
			{ tex = "vfx_star4", amount = 16, life = NR(0.5, 0.9), size = 0.45, speed = NR(5, 9), drag = 4, at = "head", color = cs(WHITE, rgb(255, 70, 64)) },
			{ tex = "vfx_spark", amount = 14, life = NR(0.3, 0.6), size = 0.32, speed = NR(6, 9), drag = 5, color = cs(WHITE, rgb(150, 130, 255)) },
			{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.5, 0.5), size = 1.6, grow = 4, flat = true, at = "feet", color = cs(rgb(255, 70, 64)), alpha = 0.2 },
		},
	}

	-- Mythic -------------------------------------------------------------------------------------------------------------

	S.TaurusBull = { -- a proud heavy stance: snorts, slow head swings, ear flicks and a swishing tail under its turning star crown; trick: paws the ground, then a horn toss
		tier = 6,
		trick = "horn toss",
		dur = 2,
		burstAt = 0.6,
		idle = function(h: Data, t: number, a: number): CFrame
			local snort = pulse(t, 3.7, 0.35)
			h.spin += (1.2 * t) % PI2
			h.headY += 0.15 * math.sin(t * 0.6) * a
			h.headP -= 0.12 * snort * a
			h.earR += 0.3 * pulse(t + 1.1, 2.6, 0.18) * a
			h.tailY += 0.35 * math.sin(t * 2.2) * a
			return CFrame.new(0, h.h * 0.01 * math.sin(t * 1.4) * a, 0) * CFrame.Angles(0, 0, 0.025 * math.sin(t * 0.7) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local paw = smooth(seg(u, 0, 0.15)) * (1 - smooth(seg(u, 0.45, 0.55)))
			local toss = bell(seg(u, 0.5, 0.75))
			h.spin += 10 * bell(u)
			h.headP += -0.3 * paw + 0.5 * toss
			h.headR += 0.2 * toss
			h.tailY += 0.5 * math.sin(u * 30) * bell(u)
			return CFrame.new(0, h.h * 0.08 * toss, -h.h * 0.1 * toss) * about(0, h.len * 0.3, 0.05 * math.sin(u * 50) * paw + 0.12 * toss, 0, 0)
		end,
		aura = {
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.6), size = 0.28, color = cs(WHITE, rgb(255, 206, 80)) },
			{ tex = "vfx_star4", amount = 0.3, life = NR(1.2, 1.8), size = 0.22, speed = NR(0.1, 0.3), accel = V(0, 0.3, 0), color = cs(rgb(255, 244, 196), rgb(120, 150, 255)) },
		},
		burst = {
			{ tex = "vfx_dust", alt = "vfx_glow", amount = 6, life = NR(0.5, 0.8), size = 0.6, grow = 1.6, speed = NR(3, 5), spread = Vector2.new(80, 80), drag = 5, at = "feet", color = cs(rgb(235, 240, 255)), alpha = 0.35, light = 0.3 },
			{ tex = "vfx_star4", amount = 18, life = NR(0.6, 1), size = 0.45, speed = NR(5, 9), drag = 4, at = "head", color = cs(WHITE, rgb(255, 206, 80)) },
			{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.5, 0.5), size = 2, grow = 4.5, flat = true, at = "feet", color = cs(rgb(255, 206, 80)), alpha = 0.15 },
		},
	}

	-- Sacred -------------------------------------------------------------------------------------------------------------

	S.PolarisBear = { -- a teddy sway on its hind legs with swinging arms, ear twitches and a slow star tail, the halo turning; trick: reaches for the sky and spins as the pole star flares
		tier = 7,
		trick = "pole star spin",
		dur = 2.2,
		burstAt = 0.6,
		idle = function(h: Data, t: number, a: number): CFrame
			local s = math.sin(t * 1.2)
			h.spin += (1.2 * t) % PI2
			h.armAlt += 0.15 * s * a
			h.armP += 0.05 * math.sin(t * 2.4) * a
			h.earR += 0.3 * pulse(t + 0.4, 2.8, 0.18) * a
			h.tailY += 0.3 * math.sin(t * 0.9) * a
			h.headR += 0.08 * s * a
			return CFrame.new(h.h * 0.015 * s * a, 0, 0) * CFrame.Angles(0, 0, 0.04 * s * a)
		end,
		play = function(h: Data, u: number): CFrame
			local reach = smooth(seg(u, 0, 0.3)) * (1 - smooth(seg(u, 0.8, 1)))
			local hop = arc(seg(u, 0.35, 0.7))
			h.spin += 14 * bell(u)
			h.armP += 1.1 * reach
			h.headP += 0.35 * reach
			h.tailY += 0.5 * math.sin(u * 25) * reach
			return CFrame.new(0, h.h * 0.25 * hop, 0) * CFrame.Angles(0, smooth(seg(u, 0.3, 0.75)) * PI2, 0)
		end,
		aura = {
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.6), size = 0.28, color = cs(WHITE, rgb(255, 240, 170)) },
			{ tex = "vfx_star4", amount = 0.3, life = NR(1.4, 2), size = 0.22, speed = NR(0.1, 0.3), accel = V(0, 0.3, 0), color = cs(WHITE, rgb(120, 170, 255)) },
			{ tex = "vfx_glow", amount = 0.2, life = NR(1.2, 1.8), size = 0.5, grow = 1.5, speed = NR(0.2, 0.5), accel = V(0, 0.4, 0), at = "head", color = cs(rgb(255, 240, 170)), alpha = 0.6 },
		},
		burst = {
			{ tex = "vfx_star4", amount = 20, life = NR(0.6, 1.1), size = 0.45, speed = NR(5, 9), drag = 4, at = "head", color = cs(WHITE, rgb(255, 240, 170)) },
			{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 12, life = NR(0.6, 1), size = 0.4, speed = NR(2, 4), drag = 2, accel = V(0, 4, 0), color = cs(WHITE, rgb(120, 170, 255)) },
			{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(255, 240, 170)), alpha = 0.25 },
		},
	}

	-- Divine -------------------------------------------------------------------------------------------------------------

	S.CapricornSeagoat = { -- a swimming float: front legs paddle, the coiled fish tail sweeps, fins of light breathe, the halo turning; trick: a rising corkscrew with a splash of light
		tier = 8,
		trick = "sea-goat corkscrew",
		dur = 2.1,
		burstAt = 0.55,
		idle = function(h: Data, t: number, a: number): CFrame
			local w = t * 1.5
			h.spin += (1.2 * t) % PI2
			h.armP += 0.3 * math.sin(w * 2) * a
			h.armAlt += 0.25 * math.sin(w * 2) * a
			h.tailY += 0.35 * math.sin(w + 1.0) * a
			h.wingR += 0.12 * math.sin(w * 1.3) * a
			h.earR += 0.3 * pulse(t + 0.9, 2.9, 0.2) * a
			h.headP += 0.05 * math.sin(w) * a
			return CFrame.new(0, h.h * 0.04 * math.sin(w * 0.5) * a, 0) * CFrame.Angles(0.05 * math.sin(w) * a, 0.08 * math.sin(w * 0.5) * a, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local e = bell(u)
			h.spin += 14 * e
			h.armP += 0.7 * math.sin(u * 30) * e
			h.tailY += 0.6 * math.sin(u * 24) * e
			h.wingR += 0.6 * e
			h.headP += 0.3 * e
			return CFrame.new(0, h.h * 0.55 * arc(seg(u, 0.05, 0.95)), 0) * about(h.h * 0.5, 0, 0.3 * e, smooth(seg(u, 0.15, 0.85)) * PI2, 0)
		end,
		aura = {
			{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.4, life = NR(1.4, 2), size = 0.26, grow = 1.3, speed = NR(0.3, 0.6), accel = V(0, 0.6, 0), color = cs(WHITE, rgb(40, 196, 176)), alpha = 0.3 },
			{ tex = "vfx_feather", amount = 0.3, life = NR(1.6, 2.2), size = 0.3, speed = NR(0.2, 0.5), accel = V(0, -0.5, 0), spin = NR(-90, 90), color = cs(WHITE, rgb(196, 170, 255)), light = 0.4 },
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(1, 1.5), size = 0.26, color = cs(WHITE, rgb(170, 120, 255)) },
		},
		burst = {
			{ tex = "vfx_wisp", alt = "vfx_streak", amount = 8, life = NR(0.4, 0.7), size = 0.6, grow = 0.5, speed = NR(6, 10), spread = Vector2.new(25, 25), drag = 4, color = cs(rgb(220, 210, 255), rgb(170, 120, 255)), alpha = 0.25 },
			{ tex = "vfx_bubble", alt = "vfx_glow", amount = 12, life = NR(0.6, 1.1), size = 0.35, grow = 1.4, speed = NR(2, 4), drag = 2, accel = V(0, 3, 0), color = cs(WHITE, rgb(40, 196, 176)), alpha = 0.25 },
			{ tex = "vfx_feather", alt = "vfx_streak", amount = 6, life = NR(0.9, 1.4), size = 0.4, speed = NR(3, 5), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(WHITE, rgb(196, 170, 255)), light = 0.4 },
			{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(170, 120, 255)), alpha = 0.25 },
		},
	}

	-- Celestial ----------------------------------------------------------------------------------------------------------

	S.AriesRam = { -- springy lamb bounces with head-butt nods, ear flicks and a busy little wag; trick: a ram charge that ends in a horn butt and a star flash
		tier = 9,
		trick = "ram charge",
		dur = 1.9,
		burstAt = 0.62,
		idle = function(h: Data, t: number, a: number): CFrame
			local bounce = pulse(t, 2.6, 0.5)
			h.headP -= 0.2 * pulse(t + 1.3, 3.4, 0.3) * a
			h.earR += 0.3 * pulse(t + 0.5, 2.3, 0.15) * a
			h.tailY += 0.4 * math.sin(t * 9) * pulse(t, 1.8, 0.6) * a
			h.headY += 0.12 * math.sin(t * 0.8) * a
			return CFrame.new(0, h.h * 0.08 * bounce * a, 0)
		end,
		play = function(h: Data, u: number): CFrame
			local back = smooth(seg(u, 0, 0.3)) * (1 - smooth(seg(u, 0.3, 0.5)))
			local butt = bell(seg(u, 0.5, 0.75))
			h.headP += 0.2 * back - 0.5 * butt
			h.tailY += 0.6 * math.sin(u * 40) * bell(u)
			h.earR += 0.4 * butt
			return CFrame.new(0, h.h * 0.1 * arc(seg(u, 0.4, 0.65)), h.h * 0.1 * back - h.h * 0.15 * butt) * about(0, 0, -0.1 * butt, 0, 0)
		end,
		aura = {
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.6), size = 0.28, color = cs(WHITE, rgb(255, 206, 70)) },
			{ tex = "vfx_star4", amount = 0.35, life = NR(1.2, 1.8), size = 0.24, speed = NR(0.1, 0.4), accel = V(0, 0.3, 0), color = cs(WHITE, rgb(255, 110, 120)) },
			{ tex = "vfx_glow", amount = 0.2, life = NR(1.2, 1.8), size = 0.5, grow = 1.5, speed = NR(0.3, 0.6), accel = V(0, 0.6, 0), color = cs(rgb(255, 220, 200)), alpha = 0.6 },
		},
		burst = {
			{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.5, 0.5), size = 1.8, grow = 4, flat = true, at = "feet", color = cs(rgb(255, 206, 70)), alpha = 0.15 },
			{ tex = "vfx_star4", amount = 20, life = NR(0.6, 1), size = 0.45, speed = NR(5, 9), drag = 4, at = "head", color = cs(WHITE, rgb(255, 110, 120)) },
			{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 12, life = NR(0.6, 1), size = 0.4, speed = NR(2, 4), drag = 2, accel = V(0, 4, 0), color = cs(WHITE, rgb(255, 206, 70)) },
		},
	}

	-- Secret -------------------------------------------------------------------------------------------------------------

	S.ZenithGiraffe = { -- a slow swaying neck that gazes about, ear flicks and tail swishes under the turning ring of stars; trick: stretches up to the zenith and the star ring flares
		tier = 13,
		trick = "zenith stretch",
		dur = 2.4,
		burstAt = 0.55,
		idle = function(h: Data, t: number, a: number): CFrame
			h.spin += (1.0 * t) % PI2
			h.headY += 0.2 * math.sin(t * 0.5) * a
			h.headR += 0.06 * math.sin(t * 0.8) * a
			h.headP += 0.05 * math.sin(t * 1.1) * a
			h.earR += 0.35 * pulse(t + 0.8, 2.5, 0.18) * a
			h.tailY += 0.35 * math.sin(t * 2) * a
			return CFrame.new(0, h.h * 0.005 * math.sin(t * 1.6) * a, 0) * CFrame.Angles(0, 0, 0.02 * math.sin(t * 0.5) * a)
		end,
		play = function(h: Data, u: number): CFrame
			local up = smooth(seg(u, 0, 0.45)) * (1 - smooth(seg(u, 0.75, 1)))
			h.spin += 16 * bell(u)
			h.headP += 0.35 * up
			h.earR += 0.4 * up
			h.tailY += 0.5 * math.sin(u * 25) * up
			return CFrame.new(0, h.h * 0.05 * up, 0) * about(0, h.len * 0.3, 0.12 * up, 0, 0)
		end,
		aura = {
			{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.5, life = NR(1, 1.6), size = 0.3, speed = NR(0.1, 0.4), at = "head", color = cs(WHITE, rgb(120, 230, 255)) },
			{ tex = "vfx_star4", amount = 0.35, life = NR(1.4, 2), size = 0.24, speed = NR(0.1, 0.3), accel = V(0, 0.3, 0), color = cs(WHITE, rgb(255, 170, 140)) },
			{ tex = "vfx_wisp", alt = "vfx_glow", amount = 0.25, life = NR(1.6, 2.4), size = 0.8, grow = 1.4, speed = NR(0.2, 0.5), accel = V(0, 0.5, 0), at = "head", color = cs(rgb(120, 230, 255), rgb(255, 168, 104)), alpha = 0.4 },
		},
		burst = {
			{ tex = "vfx_vortex", alt = "vfx_ring", amount = 1, life = NR(0.9, 0.9), size = 2.5, grow = 3, flat = true, spin = NR(180, 240), at = "feet", color = cs(rgb(120, 230, 255), rgb(255, 170, 140)), alpha = 0.15 },
			{ tex = "vfx_star4", amount = 24, life = NR(0.6, 1.1), size = 0.45, speed = NR(5, 9), drag = 4, at = "head", color = cs(WHITE, rgb(120, 230, 255)) },
			{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 14, life = NR(0.6, 1), size = 0.4, speed = NR(2, 4), drag = 2, accel = V(0, 4, 0), at = "head", color = cs(WHITE, rgb(255, 240, 200)) },
			{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.6, 0.6), size = 2.5, grow = 5, flat = true, at = "feet", color = cs(rgb(120, 230, 255)), alpha = 0.15 },
		},
	}
end
