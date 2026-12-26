--!nocheck
-- PetStylesD18: the styles of the pets of sections 13-16, in their own module because a script's
-- Source tops out at 200,000 characters. PetStyles calls this with its S table and the helpers below.
return function(env)
	local S = env.S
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

		-- Section 13 (Chrono Sanctum), Day 18 wave 3: PetStyles entries for ClockworkCuckoo, BygoneDodo, PendulumAnkylo,
		-- DialTriceratops, SabreCub, MillenniumCrane, ParadoxPtero, EpochMammoth, RelicPlesio (tiers 5 to 13: Legendary,
		-- Mythic, Sacred, Divine, Celestial, Eternal 10, Cosmic 11, Supreme 12, Secret 13).
		-- Handles driven, all in the sculpts (tools/art/pets11/s13.py):
		--   ClockworkCuckoo Head, WingL/WingR, Tail (the pendulum) | BygoneDodo Head, WingL/WingR, Tail, Crown (the gear, spin)
		--   PendulumAnkylo Head, Tail (the pendulum club), Halo | DialTriceratops Head (it carries the frill), Tail, Halo
		--   SabreCub Head, Tail; its Star circles on its own motion | MillenniumCrane Head, WingL/WingR, Tail, Ring (the sand loop, spin)
		--   ParadoxPtero Head, WingL/WingR, Tail; its Planet part circles on its own motion
		--   EpochMammoth Head, Tail, Crown, Halo, Core (the clock hands on the tower, spin); Halo2 turns on its own motion
		--   RelicPlesio Head, FinL/FinR (the front flippers, wing channel), Tail, Core (the hourglass, spin); Fin2L/Fin2R flutter on their own motion

		-- Legendary ----------------------------------------------------------------------------------------------------------

		S.ClockworkCuckoo = { -- a perky stand with the pendulum tail ticking side to side, quick head tilts and little wing shrugs; trick: pops up and bows twice like a cuckoo striking the hour
			tier = 5,
			trick = "cuckoo call",
			dur = 1.8,
			burstAt = 0.45,
			idle = function(h: Data, t: number, a: number): CFrame
				h.tailY += 0.45 * steps(t, 0.6, { 1, -1 }, 0.16) * a
				h.headR += 0.14 * steps(t, 1.7, { 0, 1, 0, -1 }, 0.15) * a
				h.headP += 0.12 * pulse(t + 0.6, 3.1, 0.3) * a
				h.wingR += 0.1 * pulse(t, 2.9, 0.35) * a
				return CFrame.new(0, h.h * 0.02 * pulse(t, 0.6, 0.2) * a, 0)
			end,
			play = function(h: Data, u: number): CFrame
				local hop = arc(seg(u, 0.1, 0.5))
				local bow = math.max(0, math.sin(seg(u, 0.25, 0.9) * PI2 * 2)) * (1 - smooth(seg(u, 0.85, 1)))
				h.headP += 0.3 * hop - 0.35 * bow
				h.wingR += 0.6 * hop + 0.3 * bow
				h.tailY += 0.8 * math.sin(u * 40) * bell(u)
				return CFrame.new(0, h.h * 0.25 * hop, -h.h * 0.06 * bow) * about(h.h * 0.3, 0, -0.3 * bow, 0, 0)
			end,
			aura = {
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.5, life = NR(1, 1.5), size = 0.26, color = cs(WHITE, rgb(255, 236, 170)) },
				{ tex = "vfx_feather", amount = 0.3, life = NR(1.6, 2.2), size = 0.28, speed = NR(0.2, 0.5), accel = V(0, -0.5, 0), spin = NR(-90, 90), color = cs(rgb(120, 220, 228), rgb(60, 190, 200)), light = 0.3 },
			},
			burst = {
				{ tex = "vfx_feather", alt = "vfx_streak", amount = 6, life = NR(0.9, 1.4), size = 0.38, speed = NR(3, 5), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(rgb(120, 220, 228), rgb(60, 190, 200)), light = 0.4 },
				{ tex = "vfx_star4", amount = 12, life = NR(0.5, 0.9), size = 0.4, speed = NR(4, 7), drag = 4, at = "head", color = cs(WHITE, rgb(255, 236, 170)) },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.3, grow = 3.5, flat = true, at = "feet", color = cs(rgb(255, 236, 170)), alpha = 0.25 },
			},
		}

		-- Mythic -------------------------------------------------------------------------------------------------------------

		S.BygoneDodo = { -- a dozy sway with slow nods, tiny wing flutters and the glowing tail tuft wagging under its turning gear crown; trick: checks its pocket watch, startles and flaps about in a hurry
			tier = 6,
			trick = "late again",
			dur = 2.2,
			burstAt = 0.5,
			idle = function(h: Data, t: number, a: number): CFrame
				local s = math.sin(t * 1.1)
				h.spin += (0.8 * t) % PI2
				h.headP -= 0.14 * pulse(t, 4.3, 1.4) * a
				h.headY += 0.14 * math.sin(t * 0.5) * a
				h.wingR += 0.25 * pulse(t + 1.5, 3.3, 0.4) * math.abs(math.sin(t * 16)) * a
				h.tailY += 0.3 * math.sin(t * 5) * pulse(t, 2.4, 0.8) * a
				return CFrame.new(h.h * 0.012 * s * a, 0, 0) * CFrame.Angles(0, 0, 0.035 * s * a)
			end,
			play = function(h: Data, u: number): CFrame
				local look = smooth(seg(u, 0, 0.25)) * (1 - smooth(seg(u, 0.4, 0.5)))
				local panic = smooth(seg(u, 0.45, 0.55)) * (1 - smooth(seg(u, 0.88, 1)))
				h.spin += 12 * bell(u)
				h.headP += -0.45 * look + 0.25 * panic
				h.wingR += 0.9 * math.abs(math.sin(u * 60)) * panic
				h.tailY += 0.6 * math.sin(u * 50) * panic
				return CFrame.new(0, h.h * 0.12 * math.abs(math.sin(u * 22)) * panic, 0) * CFrame.Angles(0, 0.35 * math.sin(u * 22) * panic, 0)
			end,
			aura = {
				{ tex = "vfx_dust", alt = "vfx_glow", amount = 0.4, life = NR(1.2, 1.8), size = 0.3, grow = 1.4, speed = NR(0.2, 0.5), accel = V(0, 0.5, 0), color = cs(rgb(255, 232, 160), rgb(255, 206, 90)), alpha = 0.4 },
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(1, 1.5), size = 0.26, at = "head", color = cs(WHITE, rgb(255, 206, 90)) },
			},
			burst = {
				{ tex = "vfx_dust", alt = "vfx_glow", amount = 8, life = NR(0.6, 1), size = 0.5, grow = 1.6, speed = NR(2, 4), spread = Vector2.new(70, 70), drag = 3, accel = V(0, 2, 0), color = cs(rgb(255, 232, 160), rgb(255, 206, 90)), alpha = 0.35 },
				{ tex = "vfx_star4", amount = 14, life = NR(0.5, 0.9), size = 0.4, speed = NR(4, 7), drag = 4, at = "head", color = cs(WHITE, rgb(255, 206, 90)) },
				{ tex = "vfx_feather", alt = "vfx_streak", amount = 5, life = NR(0.9, 1.4), size = 0.36, speed = NR(3, 5), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(rgb(196, 212, 236), rgb(150, 172, 206)), light = 0.4 },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(255, 206, 90)), alpha = 0.25 },
			},
		}

		-- Sacred -------------------------------------------------------------------------------------------------------------

		S.PendulumAnkylo = { -- a low heavy stance with slow looks and deep breaths while the pendulum club ticks side to side under the turning halo; trick: winds the club far back and swings it through three times
			tier = 7,
			trick = "tick tock swing",
			dur = 2.2,
			burstAt = 0.42,
			idle = function(h: Data, t: number, a: number): CFrame
				h.spin += (1.0 * t) % PI2
				h.tailY += 0.5 * steps(t, 0.9, { 1, -1 }, 0.3) * a
				h.headY += 0.16 * math.sin(t * 0.6) * a
				h.headP += 0.05 * math.sin(t * 1.3) * a
				return CFrame.new(0, h.h * 0.012 * math.sin(t * 1.6) * a, 0) * CFrame.Angles(0, 0, 0.02 * math.sin(t * 0.8) * a)
			end,
			play = function(h: Data, u: number): CFrame
				local wind = smooth(seg(u, 0, 0.3)) * (1 - smooth(seg(u, 0.3, 0.42)))
				local swing = math.sin(seg(u, 0.36, 0.95) * PI2 * 1.5) * smooth(seg(u, 0.36, 0.42)) * (1 - smooth(seg(u, 0.85, 1)))
				h.spin += 12 * bell(u)
				h.tailY += 0.9 * wind - 1.1 * swing
				h.headY += -0.25 * wind + 0.2 * swing
				return CFrame.Angles(0, 0.12 * wind - 0.16 * swing, 0.04 * swing)
			end,
			aura = {
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.6), size = 0.26, color = cs(WHITE, rgb(64, 224, 200)) },
				{ tex = "vfx_glow", amount = 0.2, life = NR(1.2, 1.8), size = 0.5, grow = 1.5, speed = NR(0.2, 0.5), accel = V(0, 0.4, 0), at = "head", color = cs(rgb(255, 238, 160)), alpha = 0.6 },
				{ tex = "vfx_dust", alt = "vfx_glow", amount = 0.25, life = NR(1.2, 1.8), size = 0.3, grow = 1.4, speed = NR(0.2, 0.4), accel = V(0, 0.4, 0), at = "feet", color = cs(rgb(226, 186, 120)), alpha = 0.5, light = 0.2 },
			},
			burst = {
				{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.5, 0.5), size = 1.8, grow = 4, flat = true, at = "feet", color = cs(rgb(64, 224, 200)), alpha = 0.15 },
				{ tex = "vfx_spark", amount = 14, life = NR(0.3, 0.6), size = 0.32, speed = NR(6, 9), drag = 5, color = cs(WHITE, rgb(200, 140, 70)) },
				{ tex = "vfx_star4", amount = 12, life = NR(0.5, 0.9), size = 0.4, speed = NR(4, 7), drag = 4, color = cs(WHITE, rgb(64, 224, 200)) },
			},
		}

		-- Divine -------------------------------------------------------------------------------------------------------------

		S.DialTriceratops = { -- a proud planted stance: slow head sways that show off the dial, snorts, a swishing tail and the halo turning; trick: rears, lifts the clock face to the sky and strikes the hour twice
			tier = 8,
			trick = "strike the hour",
			dur = 2.2,
			burstAt = 0.55,
			idle = function(h: Data, t: number, a: number): CFrame
				local snort = pulse(t, 4.1, 0.35)
				h.spin += (1.0 * t) % PI2
				h.headY += 0.16 * math.sin(t * 0.55) * a
				h.headR += 0.05 * math.sin(t * 0.9) * a
				h.headP -= 0.1 * snort * a
				h.tailY += 0.3 * math.sin(t * 1.8) * a
				return CFrame.new(0, h.h * 0.01 * math.sin(t * 1.5) * a, 0)
			end,
			play = function(h: Data, u: number): CFrame
				local rear = smooth(seg(u, 0, 0.4)) * (1 - smooth(seg(u, 0.75, 1)))
				local toll = math.max(0, math.sin(seg(u, 0.45, 0.85) * PI2 * 2)) * rear
				h.spin += 14 * bell(u)
				h.headP += 0.3 * rear + 0.12 * toll
				h.tailY += 0.5 * math.sin(u * 26) * rear
				return CFrame.new(0, h.h * 0.03 * toll, 0) * about(0, h.len * 0.3, 0.16 * rear, 0, 0)
			end,
			aura = {
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.6), size = 0.28, at = "head", color = cs(WHITE, rgb(60, 150, 255)) },
				{ tex = "vfx_glow", amount = 0.25, life = NR(1.2, 1.8), size = 0.5, grow = 1.5, speed = NR(0.2, 0.5), accel = V(0, 0.4, 0), at = "head", color = cs(rgb(255, 244, 190)), alpha = 0.6 },
				{ tex = "vfx_star4", amount = 0.3, life = NR(1.2, 1.8), size = 0.22, speed = NR(0.1, 0.3), accel = V(0, 0.3, 0), color = cs(WHITE, rgb(110, 228, 170)) },
			},
			burst = {
				{ tex = "vfx_ring", amount = 2, life = NR(0.5, 0.7), size = 1.2, grow = 4, at = "head", color = cs(rgb(255, 244, 190)), alpha = 0.3 },
				{ tex = "vfx_star4", amount = 18, life = NR(0.6, 1), size = 0.45, speed = NR(5, 9), drag = 4, at = "head", color = cs(WHITE, rgb(60, 150, 255)) },
				{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 12, life = NR(0.6, 1), size = 0.4, speed = NR(2, 4), drag = 2, accel = V(0, 4, 0), at = "head", color = cs(WHITE, rgb(255, 244, 190)) },
				{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.5, 0.5), size = 1.8, grow = 4, flat = true, at = "feet", color = cs(rgb(60, 150, 255)), alpha = 0.15 },
			},
		}

		-- Celestial ----------------------------------------------------------------------------------------------------------

		S.SabreCub = { -- a playful cub: wiggles as if about to pounce, curious head tilts and a busy bobtail while its star circles; trick: a crouch, then a high sabre pounce
			tier = 9,
			trick = "sabre pounce",
			dur = 1.8,
			burstAt = 0.72,
			idle = function(h: Data, t: number, a: number): CFrame
				local wig = pulse(t, 3.6, 0.9)
				h.headR += 0.16 * steps(t, 2.2, { 0, 1, 0, -1 }, 0.25) * a
				h.headP += (0.08 * math.sin(t * 1.4) - 0.12 * wig) * a
				h.tailY += 0.5 * math.sin(t * 11) * (0.3 + 0.7 * wig) * a
				return CFrame.new(0, h.h * 0.01 * math.abs(math.sin(t * 1.4)) * a, 0) * CFrame.Angles(0, 0.06 * math.sin(t * 9) * wig * a, 0)
			end,
			play = function(h: Data, u: number): CFrame
				local crouch = smooth(seg(u, 0, 0.3)) * (1 - smooth(seg(u, 0.3, 0.4)))
				local air = seg(u, 0.35, 0.75)
				local leap = arc(air)
				h.headP += -0.2 * crouch + 0.35 * leap - 0.5 * bell(seg(u, 0.65, 0.85))
				h.tailY += 0.6 * math.sin(u * 40) * bell(u)
				return CFrame.new(0, h.h * 0.45 * leap, -h.h * 0.2 * bell(air)) * about(h.h * 0.4, 0, 0.35 * math.cos(air * PI) * leap - 0.08 * crouch, 0, 0)
			end,
			aura = {
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.6), size = 0.28, color = cs(WHITE, rgb(64, 224, 200)) },
				{ tex = "vfx_star4", amount = 0.35, life = NR(1.2, 1.8), size = 0.24, speed = NR(0.1, 0.4), accel = V(0, 0.3, 0), color = cs(WHITE, rgb(255, 214, 140)) },
				{ tex = "vfx_dust", alt = "vfx_glow", amount = 0.2, life = NR(1.2, 1.8), size = 0.3, grow = 1.4, speed = NR(0.2, 0.4), accel = V(0, 0.4, 0), at = "feet", color = cs(rgb(255, 232, 170)), alpha = 0.5, light = 0.3 },
			},
			burst = {
				{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.5, 0.5), size = 1.8, grow = 4, flat = true, at = "feet", color = cs(rgb(64, 224, 200)), alpha = 0.15 },
				{ tex = "vfx_star4", amount = 20, life = NR(0.6, 1), size = 0.45, speed = NR(5, 9), drag = 4, color = cs(WHITE, rgb(64, 224, 200)) },
				{ tex = "vfx_dust", alt = "vfx_glow", amount = 6, life = NR(0.5, 0.8), size = 0.6, grow = 1.6, speed = NR(3, 5), spread = Vector2.new(80, 80), drag = 5, at = "feet", color = cs(rgb(255, 232, 170)), alpha = 0.35, light = 0.3 },
			},
		}

		-- Eternal ------------------------------------------------------------------------------------------------------------

		S.MillenniumCrane = { -- a stately poise: the long neck sways and dips to preen, the wings shrug and the bustle sways inside the ever-turning ribbon of sand; trick: a crane dance, a bow and then a leaping turn with wings wide while the sand whirls
			tier = 10,
			trick = "crane dance",
			dur = 2.4,
			burstAt = 0.5,
			idle = function(h: Data, t: number, a: number): CFrame
				local preen = pulse(t, 5.2, 1.6)
				h.spin += (0.5 * t) % PI2
				h.headY += (0.14 * math.sin(t * 0.6) + 0.35 * preen) * a
				h.headP += (0.05 * math.sin(t * 1.1) - 0.3 * preen) * a
				h.wingR += 0.12 * pulse(t + 2, 4.4, 0.8) * a
				h.tailY += 0.12 * math.sin(t * 0.9) * a
				return CFrame.new(0, h.h * 0.008 * math.abs(math.sin(t * 0.65)) * a, 0) * CFrame.Angles(0, 0, 0.015 * math.sin(t * 0.6) * a)
			end,
			play = function(h: Data, u: number): CFrame
				local bow = smooth(seg(u, 0, 0.2)) * (1 - smooth(seg(u, 0.2, 0.35)))
				local open = smooth(seg(u, 0.25, 0.4)) * (1 - smooth(seg(u, 0.8, 1)))
				local leap = arc(seg(u, 0.3, 0.8))
				h.spin += 18 * bell(u)
				h.wingR += 0.3 * bow + 0.9 * open + 0.2 * math.sin(u * 30) * leap
				h.headP += -0.4 * bow + 0.3 * leap
				h.tailP += 0.3 * leap
				return CFrame.new(0, h.h * 0.3 * leap, 0) * CFrame.Angles(0, smooth(seg(u, 0.3, 0.8)) * PI2, 0)
			end,
			aura = {
				{ tex = "vfx_dust", alt = "vfx_glow", amount = 0.4, life = NR(1.4, 2), size = 0.28, grow = 1.3, speed = NR(0.2, 0.5), accel = V(0, 0.6, 0), at = "feet", color = cs(rgb(255, 240, 200), rgb(255, 214, 110)), alpha = 0.35 },
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.6), size = 0.28, color = cs(WHITE, rgb(255, 214, 110)) },
				{ tex = "vfx_feather", amount = 0.2, life = NR(1.6, 2.2), size = 0.3, speed = NR(0.2, 0.5), accel = V(0, -0.5, 0), spin = NR(-90, 90), color = cs(WHITE, rgb(226, 230, 244)), light = 0.4 },
			},
			burst = {
				{ tex = "vfx_vortex", alt = "vfx_ring", amount = 1, life = NR(0.9, 0.9), size = 2.4, grow = 3, flat = true, spin = NR(180, 240), at = "feet", color = cs(rgb(255, 240, 200), rgb(255, 214, 110)), alpha = 0.15 },
				{ tex = "vfx_dust", alt = "vfx_glow", amount = 12, life = NR(0.7, 1.2), size = 0.45, grow = 1.5, speed = NR(2, 4), spread = Vector2.new(80, 80), drag = 2, accel = V(0, 3, 0), at = "feet", color = cs(rgb(255, 240, 200), rgb(255, 214, 110)), alpha = 0.3 },
				{ tex = "vfx_star4", amount = 20, life = NR(0.6, 1.1), size = 0.45, speed = NR(5, 9), drag = 4, color = cs(WHITE, rgb(255, 214, 110)) },
				{ tex = "vfx_feather", alt = "vfx_streak", amount = 8, life = NR(0.9, 1.4), size = 0.4, speed = NR(3, 5), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(WHITE, rgb(226, 230, 244)), light = 0.4 },
			},
		}

		-- Cosmic -------------------------------------------------------------------------------------------------------------

		S.ParadoxPtero = { -- a slow soar on wide starry wings: deep wing beats, a scanning head and a steering tail while its two planets circle below; trick: a backward loop the loop that leaves a ring of stars
			tier = 11,
			trick = "paradox loop",
			dur = 2.2,
			burstAt = 0.5,
			idle = function(h: Data, t: number, a: number): CFrame
				local w = t * 1.5
				h.wingR += (0.22 * math.sin(w) + 0.1) * a
				h.headY += 0.35 * steps(t, 2.3, { 0, 0.6, 0, -0.6 }, 0.3) * a
				h.headP += 0.06 * math.sin(w - 0.6) * a
				h.tailY += 0.2 * math.sin(t * 0.9) * a
				return CFrame.new(0, h.h * 0.05 * math.sin(w - 0.9) * a, 0) * CFrame.Angles(0.04 * math.sin(w) * a, 0, 0.05 * math.sin(t * 0.7) * a)
			end,
			play = function(h: Data, u: number): CFrame
				local e = bell(u)
				local loop = smooth(seg(u, 0.15, 0.85)) * PI2
				h.wingR += 0.5 * e + 0.4 * math.sin(u * 34) * e
				h.headP += 0.25 * e
				h.tailP += 0.3 * e
				return CFrame.new(0, h.h * 0.45 * e, 0) * about(h.h * 0.5, 0, loop, 0, 0)
			end,
			aura = {
				{ tex = "vfx_nebula", alt = "vfx_glow", amount = 0.2, life = NR(1.8, 2.6), size = 0.9, grow = 1.4, speed = NR(0.1, 0.3), spin = NR(-20, 20), color = cs(rgb(150, 90, 255), rgb(40, 120, 220)), alpha = 0.6 },
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.5, life = NR(1, 1.6), size = 0.3, color = cs(WHITE, rgb(160, 255, 110)) },
				{ tex = "vfx_star4", amount = 0.3, life = NR(1.4, 2), size = 0.22, speed = NR(0.1, 0.3), accel = V(0, 0.3, 0), color = cs(WHITE, rgb(255, 160, 70)) },
			},
			burst = {
				{ tex = "vfx_vortex", alt = "vfx_ring", amount = 1, life = NR(0.9, 0.9), size = 2.4, grow = 3, spin = NR(180, 240), color = cs(rgb(160, 255, 110), rgb(150, 90, 255)), alpha = 0.2 },
				{ tex = "vfx_nebula", alt = "vfx_glow", amount = 5, life = NR(0.9, 1.4), size = 1.2, grow = 1.6, speed = NR(1, 2.5), drag = 2, spin = NR(-40, 40), color = cs(rgb(150, 90, 255), rgb(40, 120, 220)), alpha = 0.5 },
				{ tex = "vfx_star4", amount = 24, life = NR(0.6, 1.1), size = 0.45, speed = NR(5, 9), drag = 4, color = cs(WHITE, rgb(160, 255, 110)) },
				{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 14, life = NR(0.6, 1), size = 0.4, speed = NR(2, 4), drag = 2, color = cs(WHITE, rgb(255, 160, 70)) },
			},
		}

		-- Supreme ------------------------------------------------------------------------------------------------------------

		S.EpochMammoth = { -- a slow regal sway: the great head and trunk swing, the tail flicks, crown and halos turn and the tower's hands keep the time; trick: rears and stamps the hour while the hands whirl and a rainbow runs out from its feet
			tier = 12,
			trick = "epoch toll",
			dur = 2.6,
			burstAt = 0.62,
			idle = function(h: Data, t: number, a: number): CFrame
				local s = math.sin(t * 0.8)
				h.spin += (0.5 * t) % PI2
				h.headY += 0.14 * s * a
				h.headP += 0.07 * math.sin(t * 1.3 + 0.5) * a
				h.headR += 0.04 * math.sin(t * 0.55) * a
				h.tailY += 0.4 * math.sin(t * 3) * pulse(t, 3.2, 1.2) * a
				return CFrame.new(h.h * 0.008 * s * a, h.h * 0.008 * math.abs(math.sin(t * 0.8)) * a, 0) * CFrame.Angles(0, 0, 0.018 * s * a)
			end,
			play = function(h: Data, u: number): CFrame
				local rear = smooth(seg(u, 0, 0.45)) * (1 - smooth(seg(u, 0.55, 0.65)))
				local thump = bell(seg(u, 0.6, 0.85))
				h.spin += 26 * bell(u)
				h.headP += 0.4 * rear - 0.2 * thump
				h.tailY += 0.5 * math.sin(u * 28) * bell(u)
				return CFrame.new(0, h.h * 0.03 * thump * math.abs(math.sin(u * 60)), 0) * about(0, h.len * 0.3, 0.22 * rear, 0, 0)
			end,
			aura = {
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.5, life = NR(1, 1.6), size = 0.3, color = RAINBOW },
				{ tex = "vfx_glow", amount = 0.25, life = NR(1.2, 1.8), size = 0.5, grow = 1.5, speed = NR(0.2, 0.5), accel = V(0, 0.4, 0), at = "head", color = cs(rgb(255, 238, 160)), alpha = 0.6 },
				{ tex = "vfx_star4", amount = 0.3, life = NR(1.4, 2), size = 0.22, speed = NR(0.1, 0.3), accel = V(0, 0.3, 0), color = cs(WHITE, rgb(64, 224, 200)) },
			},
			burst = {
				{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.6, 0.6), size = 2.5, grow = 5, flat = true, at = "feet", color = RAINBOW, alpha = 0.15 },
				{ tex = "vfx_ring", amount = 2, life = NR(0.5, 0.8), size = 1.6, grow = 4, flat = true, at = "feet", color = RAINBOW, alpha = 0.25 },
				{ tex = "vfx_star4", amount = 26, life = NR(0.6, 1.1), size = 0.45, speed = NR(5, 9), drag = 4, color = RAINBOW },
				{ tex = "vfx_dust", alt = "vfx_glow", amount = 8, life = NR(0.5, 0.8), size = 0.6, grow = 1.6, speed = NR(3, 5), spread = Vector2.new(80, 80), drag = 5, at = "feet", color = cs(rgb(226, 186, 120)), alpha = 0.35, light = 0.3 },
				{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 14, life = NR(0.6, 1), size = 0.4, speed = NR(2, 4), drag = 2, accel = V(0, 4, 0), at = "head", color = cs(WHITE, rgb(255, 206, 90)) },
			},
		}

		-- Secret -------------------------------------------------------------------------------------------------------------

		S.RelicPlesio = { -- a slow swim through the air: the flippers scull, the long neck sways and gazes about, the tail steers and the hourglass on its back keeps turning; trick: time runs backward, a rising corkscrew while the hourglass spins the other way and sand streams upward
			tier = 13,
			trick = "time reversal",
			dur = 2.6,
			burstAt = 0.5,
			idle = function(h: Data, t: number, a: number): CFrame
				local w = t * 1.2
				h.spin += (0.4 * t) % PI2
				h.wingR += 0.3 * math.sin(w) * a
				h.wingP += 0.15 * math.sin(w + 1.2) * a
				h.headY += 0.2 * math.sin(t * 0.45) * a
				h.headP += 0.07 * math.sin(w - 0.8) * a
				h.headR += 0.05 * math.sin(t * 0.7) * a
				h.tailY += 0.3 * math.sin(w + 0.9) * a
				return CFrame.new(0, h.h * 0.05 * math.sin(w - 1.1) * a, 0) * about(h.h * 0.4, 0, 0.05 * math.sin(w) * a, 0.06 * math.sin(t * 0.45) * a, 0)
			end,
			play = function(h: Data, u: number): CFrame
				local e = bell(u)
				h.spin -= 30 * e
				h.wingR += 0.6 * math.sin(u * 26) * e
				h.headP += 0.4 * e
				h.tailY += 0.6 * math.sin(u * 22) * e
				return CFrame.new(0, h.h * 0.5 * arc(seg(u, 0.05, 0.95)), 0) * about(h.h * 0.4, 0, 0.25 * e, -smooth(seg(u, 0.15, 0.85)) * PI2, 0)
			end,
			aura = {
				{ tex = "vfx_dust", alt = "vfx_glow", amount = 0.4, life = NR(1.4, 2.2), size = 0.3, grow = 1.3, speed = NR(0.3, 0.6), accel = V(0, 0.9, 0), color = cs(rgb(255, 244, 200), rgb(255, 226, 130)), alpha = 0.35 },
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.5, life = NR(1, 1.6), size = 0.3, speed = NR(0.1, 0.4), color = cs(WHITE, rgb(90, 230, 210)) },
				{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.3, life = NR(1.4, 2), size = 0.26, grow = 1.3, speed = NR(0.3, 0.6), accel = V(0, 0.6, 0), color = cs(WHITE, rgb(90, 230, 210)), alpha = 0.3 },
			},
			burst = {
				{ tex = "vfx_vortex", alt = "vfx_ring", amount = 1, life = NR(0.9, 0.9), size = 2.5, grow = 3, flat = true, spin = NR(-240, -180), at = "feet", color = cs(rgb(90, 230, 210), rgb(255, 226, 130)), alpha = 0.15 },
				{ tex = "vfx_dust", alt = "vfx_glow", amount = 16, life = NR(0.8, 1.4), size = 0.45, grow = 1.5, speed = NR(2, 4), spread = Vector2.new(40, 40), drag = 1, accel = V(0, 6, 0), color = cs(rgb(255, 244, 200), rgb(255, 226, 130)), alpha = 0.3 },
				{ tex = "vfx_star4", amount = 24, life = NR(0.6, 1.1), size = 0.45, speed = NR(5, 9), drag = 4, color = cs(WHITE, rgb(255, 226, 130)) },
				{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 14, life = NR(0.6, 1), size = 0.4, speed = NR(2, 4), drag = 2, accel = V(0, 4, 0), color = cs(WHITE, rgb(90, 230, 210)) },
				{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.6, 0.6), size = 2.5, grow = 5, flat = true, at = "feet", color = cs(rgb(90, 230, 210)), alpha = 0.15 },
			},
		}

		-- Section 14, World Tree (Day 18 wave 3): paste into src/client/Pets/PetStyles.luau (or PetStylesD17) under the
		-- matching rarity headings. Handles driven (all exist in the built sculpts, tools/art/pets11/s14.py): SapdropGecko
		-- Head, Tail; DewdropCapybara Head, EarL/EarR; FruitbeakToucan Head, WingL/WingR, Tail, Halo (spin); BlossomSloth Head,
		-- WingL/WingR (the petal collar), Halo (spin); SunfurMonkey Head, EarL/EarR, ArmL/ArmR, Tail (its Star has no ROLE:
		-- "orbit" Motion only); LanternFirefly Head, WingL/WingR, Tail (the lantern), Ring (the Eternal loop, spin);
		-- LeafsailAnt Head (it carries the leaf sail and the Planet that circles it, so its head moves stay small);
		-- CrownQuetzal Head, WingL/WingR, Tail (the streamers), Crown and Halo (spin; Halo2 turns by its own "spin" Motion);
		-- RunetailSquirrel Head, EarL/EarR, Tail. Leg parts are LegFL.. / LegL.. (no ROLE), so legsP is not used.

		-- Legendary ----------------------------------------------------------------------------------------------------------

		S.SapdropGecko = { -- a low sticky-toed sway with quick lizard head turns and the sap-drop tail swinging; trick: a sticky backflip that flings drops of amber
			tier = 5,
			trick = "sap flip",
			dur = 1.6,
			burstAt = 0.62,
			idle = function(h: Data, t: number, a: number): CFrame
				local s = math.sin(t * 1.4)
				h.tailY += 0.35 * s * a
				h.tailP += 0.08 * math.sin(t * 2.8) * a
				h.headY += 0.3 * steps(t, 1.8, OWL_LOOK, 0.12) * a
				h.headR += 0.08 * math.sin(t * 0.9) * a
				return CFrame.new(h.h * 0.02 * s * a, 0, 0) * CFrame.Angles(0, 0.05 * s * a, 0.03 * s * a)
			end,
			play = function(h: Data, u: number): CFrame
				local e = bell(u)
				h.tailY += 0.5 * math.sin(u * 30) * e
				h.tailP += 0.4 * e
				h.headP += 0.2 * e
				return CFrame.new(0, h.h * 0.7 * arc(seg(u, 0.15, 0.8)), 0) * about(h.h * 0.4, 0, smooth(seg(u, 0.2, 0.75)) * PI2, 0, 0)
			end,
			aura = {
				{ tex = "vfx_raindrop", alt = "vfx_glow", amount = 0.3, life = NR(0.8, 1.2), size = 0.2, speed = NR(0, 0.2), accel = V(0, -2, 0), color = cs(rgb(255, 214, 110), rgb(255, 170, 50)), alpha = 0.2 },
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.35, life = NR(1, 1.5), size = 0.24, color = cs(WHITE, rgb(120, 200, 255)) },
			},
			burst = {
				{ tex = "vfx_raindrop", alt = "vfx_streak", amount = 12, life = NR(0.6, 1), size = 0.32, speed = NR(4, 7), spread = Vector2.new(40, 40), drag = 2, accel = V(0, -8, 0), color = cs(rgb(255, 214, 110), rgb(255, 170, 50)), alpha = 0.2 },
				{ tex = "vfx_petal", alt = "vfx_spark", amount = 5, life = NR(0.9, 1.4), size = 0.3, speed = NR(2, 4), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(rgb(120, 220, 90), rgb(60, 170, 60)), light = 0.4 },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.2, grow = 3.5, flat = true, at = "feet", color = cs(rgb(255, 196, 70)), alpha = 0.25 },
			},
		}

		-- Mythic -------------------------------------------------------------------------------------------------------------

		S.DewdropCapybara = { -- calm and slow: deep breaths, sleepy nods and ear flicks with the dewdrop balanced on its head; trick: rocks its head to balance the dewdrop, then a little hop and a splash of dew
			tier = 6,
			trick = "dewdrop balance",
			dur = 2,
			burstAt = 0.72,
			idle = function(h: Data, t: number, a: number): CFrame
				local b = math.sin(t * 1.1)
				h.headP += (0.04 * b - 0.12 * pulse(t + 1.5, 5.5, 1.2)) * a
				h.earR += 0.35 * pulse(t + 0.7, 3.4, 0.18) * a
				h.earP += 0.1 * math.sin(t * 2.2) * a
				return CFrame.new(0, h.h * 0.012 * (b + 1) * a, 0)
			end,
			play = function(h: Data, u: number): CFrame
				local e = bell(u)
				local rock = math.sin(u * PI2 * 2) * smooth(seg(u, 0, 0.2)) * (1 - smooth(seg(u, 0.55, 0.7)))
				h.headR += 0.3 * rock
				h.earR += 0.4 * e
				h.headP += 0.15 * arc(seg(u, 0.6, 0.9))
				return CFrame.new(h.h * 0.04 * rock, h.h * 0.18 * arc(seg(u, 0.62, 0.86)), 0) * CFrame.Angles(0, 0, 0.06 * rock)
			end,
			aura = {
				{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.35, life = NR(1.4, 2), size = 0.24, grow = 1.3, speed = NR(0.2, 0.5), accel = V(0, 0.5, 0), at = "head", color = cs(WHITE, rgb(120, 230, 255)), alpha = 0.3 },
				{ tex = "vfx_glow", amount = 0.25, life = NR(1.2, 1.8), size = 0.3, speed = NR(0.1, 0.3), accel = V(0, 0.3, 0), color = cs(rgb(200, 255, 170), rgb(170, 255, 130)), alpha = 0.5 },
			},
			burst = {
				{ tex = "vfx_raindrop", alt = "vfx_streak", amount = 14, life = NR(0.6, 1), size = 0.3, speed = NR(4, 7), spread = Vector2.new(40, 40), drag = 2, accel = V(0, -8, 0), at = "head", color = cs(WHITE, rgb(120, 230, 255)), alpha = 0.25 },
				{ tex = "vfx_bubble", alt = "vfx_glow", amount = 10, life = NR(0.6, 1.1), size = 0.35, grow = 1.4, speed = NR(2, 4), drag = 2, accel = V(0, 3, 0), color = cs(WHITE, rgb(120, 230, 255)), alpha = 0.25 },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(120, 230, 255)), alpha = 0.25 },
			},
		}

		-- Sacred -------------------------------------------------------------------------------------------------------------

		S.FruitbeakToucan = { -- a perky hop-hover: beak tosses, quick head tilts, wing fluffs and tail flicks under the turning halo; trick: tosses its beak back and catches a fruit in a twirl
			tier = 7,
			trick = "fruit toss",
			dur = 1.8,
			burstAt = 0.55,
			idle = function(h: Data, t: number, a: number): CFrame
				h.spin += (1.2 * t) % PI2
				h.headR += 0.15 * steps(t, 2.2, OWL_LOOK, 0.15) * a
				h.headP += 0.2 * pulse(t + 0.4, 3.6, 0.35) * a
				h.wingR += 0.15 * pulse(t + 1.8, 4.1, 0.4) * a
				h.tailP += 0.15 * pulse(t + 0.9, 2.7, 0.25) * a
				return CFrame.new(0, h.h * 0.03 * math.abs(math.sin(t * 2.2)) * a, 0)
			end,
			play = function(h: Data, u: number): CFrame
				local e = bell(u)
				local toss = smooth(seg(u, 0.05, 0.35)) * (1 - smooth(seg(u, 0.55, 0.8)))
				h.spin += 14 * e
				h.headP += 0.6 * toss
				h.wingR += 0.5 * math.sin(u * 40) * e
				h.tailP += 0.3 * e
				return CFrame.new(0, h.h * 0.4 * arc(seg(u, 0.3, 0.8)), 0) * CFrame.Angles(0, smooth(seg(u, 0.35, 0.8)) * PI2, 0)
			end,
			aura = {
				{ tex = "vfx_feather", amount = 0.25, life = NR(1.6, 2.2), size = 0.28, speed = NR(0.2, 0.5), accel = V(0, -0.5, 0), spin = NR(-90, 90), color = cs(rgb(255, 170, 40), rgb(120, 220, 90)), light = 0.3 },
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(1, 1.5), size = 0.26, at = "head", color = cs(WHITE, rgb(255, 214, 110)) },
			},
			burst = {
				{ tex = "vfx_burst_fb", alt = "vfx_glow", book = "once", amount = 1, life = NR(0.5, 0.7), size = 2, grow = 1.5, at = "head", color = cs(rgb(255, 230, 150), rgb(255, 170, 40)), alpha = 0.15 },
				{ tex = "vfx_star4", amount = 14, life = NR(0.5, 0.9), size = 0.4, speed = NR(4, 7), drag = 3, at = "head", color = cs(rgb(255, 214, 110), rgb(255, 170, 40)) },
				{ tex = "vfx_feather", alt = "vfx_streak", amount = 6, life = NR(0.9, 1.4), size = 0.4, speed = NR(3, 5), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(rgb(255, 170, 40), rgb(120, 220, 90)), light = 0.4 },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(255, 214, 110)), alpha = 0.25 },
			},
		}

		-- Divine -------------------------------------------------------------------------------------------------------------

		S.BlossomSloth = { -- a slow sleepy hang: it sways under its branch with a lazy head turn, the petal collar breathing and the halo turning; trick: swings right round its branch in a shower of petals
			tier = 8,
			trick = "blossom swing",
			dur = 2.2,
			burstAt = 0.55,
			idle = function(h: Data, t: number, a: number): CFrame
				local w = t * 0.8
				h.spin += (1.2 * t) % PI2
				h.wingR += 0.12 * math.sin(w * 1.6) * a
				h.headY += 0.25 * math.sin(w * 0.7) * a
				h.headR += 0.08 * math.sin(w) * a
				-- the pet swings about its own branch (about 0.78 of its height, along the pet's length)
				return about(h.h * 0.78, 0, 0.03 * math.sin(w * 0.6) * a, 0, 0.07 * math.sin(w) * a)
			end,
			play = function(h: Data, u: number): CFrame
				local e = bell(u)
				h.spin += 14 * e
				h.wingR += 0.5 * e
				h.headP += 0.2 * e
				return CFrame.new(0, h.h * 0.12 * e, 0) * about(h.h * 0.78, 0, 0, 0, smooth(seg(u, 0.1, 0.9)) * PI2)
			end,
			aura = {
				{ tex = "vfx_petal", alt = "vfx_spark", amount = 0.35, life = NR(1.6, 2.2), size = 0.26, speed = NR(0.1, 0.3), accel = V(0, -0.6, 0), spin = NR(-90, 90), color = cs(rgb(255, 190, 220), rgb(255, 150, 200)), light = 0.3 },
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(1, 1.5), size = 0.26, at = "head", color = cs(WHITE, rgb(255, 226, 120)) },
			},
			burst = {
				{ tex = "vfx_petal", alt = "vfx_spark", amount = 14, life = NR(0.9, 1.5), size = 0.36, speed = NR(2, 5), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(rgb(255, 190, 220), rgb(255, 150, 200)), light = 0.4 },
				{ tex = "vfx_heart", alt = "vfx_glow", amount = 4, life = NR(0.8, 1.2), size = 0.35, speed = NR(1, 2), accel = V(0, 1, 0), spin = NR(-20, 20), color = cs(rgb(255, 190, 210), rgb(255, 140, 180)), light = 0.5 },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, color = cs(rgb(255, 150, 200)), alpha = 0.25 },
			},
		}

		-- Celestial ----------------------------------------------------------------------------------------------------------

		S.SunfurMonkey = { -- a bouncy sway on its feet: arms swinging the star-fruit, ear twitches and the curled star tail bobbing under its orbiting star; trick: a cartwheel that ends with the star-fruit held up to the sky
			tier = 9,
			trick = "sun cartwheel",
			dur = 2,
			burstAt = 0.7,
			idle = function(h: Data, t: number, a: number): CFrame
				local s = math.sin(t * 1.6)
				h.armAlt += 0.12 * s * a
				h.armP += 0.06 * math.sin(t * 3.2) * a
				h.earR += 0.3 * pulse(t + 0.3, 2.6, 0.18) * a
				h.tailY += 0.25 * math.sin(t * 1.1) * a
				h.tailP += 0.08 * math.sin(t * 2.2) * a
				h.headR += 0.1 * s * a
				return CFrame.new(0, h.h * 0.02 * math.abs(math.sin(t * 3.2)) * a, 0) * CFrame.Angles(0, 0, 0.04 * s * a)
			end,
			play = function(h: Data, u: number): CFrame
				local e = bell(u)
				local wheel = smooth(seg(u, 0.1, 0.6)) * PI2
				local lift = smooth(seg(u, 0.6, 0.75)) * (1 - smooth(seg(u, 0.9, 1)))
				h.armP += 1.0 * lift + 0.4 * e
				h.tailY += 0.5 * math.sin(u * 20) * e
				h.headP += 0.3 * lift
				return CFrame.new(h.h * 0.3 * math.sin(wheel / 2), h.h * 0.2 * math.sin(wheel / 2), 0) * about(h.h * 0.5, 0, 0, 0, -wheel)
			end,
			aura = {
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.6), size = 0.28, color = cs(WHITE, rgb(255, 250, 200)) },
				{ tex = "vfx_glow", amount = 0.2, life = NR(1.2, 1.8), size = 0.5, grow = 1.5, speed = NR(0.2, 0.5), accel = V(0, 0.4, 0), at = "head", color = cs(rgb(255, 230, 150)), alpha = 0.6 },
			},
			burst = {
				{ tex = "vfx_star4", amount = 18, life = NR(0.6, 1.1), size = 0.45, speed = NR(5, 9), drag = 4, at = "head", color = cs(WHITE, rgb(255, 200, 80)) },
				{ tex = "vfx_twinkle_fb", alt = "vfx_spark", book = "loop", amount = 10, life = NR(0.6, 1), size = 0.4, speed = NR(2, 4), drag = 2, accel = V(0, 4, 0), color = cs(WHITE, rgb(120, 180, 255)) },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(255, 250, 200)), alpha = 0.25 },
			},
		}

		-- Eternal ------------------------------------------------------------------------------------------------------------

		S.LanternFirefly = { -- a buzzing hover: wings whirring and the lantern swinging under its never-ending ring of light; trick: a loop-the-loop that leaves a trail of firefly sparks
			tier = 10,
			trick = "lantern loop",
			dur = 1.8,
			burstAt = 0.5,
			idle = function(h: Data, t: number, a: number): CFrame
				h.spin += (1.2 * t) % PI2
				h.wingR += (0.15 + 0.15 * pulse(t, 2.2, 0.6)) * math.sin(t * 40) * a
				h.tailY += 0.2 * math.sin(t * 1.3) * a
				h.tailP += 0.1 * math.sin(t * 2.1) * a
				h.headR += 0.08 * math.sin(t * 0.9) * a
				return CFrame.new(h.h * 0.03 * math.sin(t * 0.7) * a, h.h * 0.06 * math.sin(t * 1.9) * a, 0) * CFrame.Angles(0.05 * math.sin(t * 1.9) * a, 0, 0)
			end,
			play = function(h: Data, u: number): CFrame
				local e = bell(u)
				h.spin += 14 * e
				h.wingR += 0.4 * math.sin(u * 90) * e
				h.tailP += 0.3 * e
				return CFrame.new(0, h.h * 0.4 * e, 0) * about(h.h * 0.5, 0, -smooth(seg(u, 0.15, 0.85)) * PI2, 0, 0)
			end,
			aura = {
				{ tex = "vfx_glow", amount = 0.5, life = NR(1.2, 1.8), size = 0.28, speed = NR(0.2, 0.5), accel = V(0, 0.4, 0), color = cs(rgb(220, 255, 140), rgb(190, 255, 90)), alpha = 0.4 },
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(1, 1.5), size = 0.26, color = cs(WHITE, rgb(255, 240, 150)) },
			},
			burst = {
				{ tex = "vfx_glow", amount = 16, life = NR(0.6, 1.1), size = 0.35, speed = NR(3, 6), drag = 3, color = cs(rgb(220, 255, 140), rgb(190, 255, 90)), alpha = 0.3 },
				{ tex = "vfx_star4", amount = 12, life = NR(0.5, 0.9), size = 0.4, speed = NR(4, 7), drag = 3, color = cs(WHITE, rgb(255, 240, 150)) },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.6, grow = 3.5, flat = true, color = cs(rgb(255, 240, 150)), alpha = 0.25 },
			},
		}

		-- Cosmic -------------------------------------------------------------------------------------------------------------

		S.LeafsailAnt = { -- a busy little march on the spot, the leaf sail rocking gently while the seed-planet circles it; trick: hops and spins under its starry leaf in a puff of stardust
			tier = 11,
			trick = "sail spin",
			dur = 1.9,
			burstAt = 0.6,
			idle = function(h: Data, t: number, a: number): CFrame
				local s = math.sin(t * 2.4)
				h.headR += 0.05 * math.sin(t * 0.8) * a
				h.headP += 0.04 * math.sin(t * 1.2) * a
				return CFrame.new(h.h * 0.01 * s * a, h.h * 0.01 * math.abs(s) * a, 0) * CFrame.Angles(0, 0.04 * math.sin(t * 0.6) * a, 0.02 * s * a)
			end,
			play = function(h: Data, u: number): CFrame
				local e = bell(u)
				h.headP += 0.08 * e
				return CFrame.new(0, h.h * 0.2 * arc(seg(u, 0.1, 0.9)), 0) * CFrame.Angles(0, smooth(seg(u, 0.1, 0.9)) * PI2, 0)
			end,
			aura = {
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.5, life = NR(1, 1.6), size = 0.26, at = "head", color = cs(WHITE, rgb(255, 230, 120)) },
				{ tex = "vfx_petal", alt = "vfx_spark", amount = 0.2, life = NR(1.6, 2.2), size = 0.26, speed = NR(0.1, 0.3), accel = V(0, -0.5, 0), spin = NR(-90, 90), color = cs(rgb(190, 255, 130), rgb(160, 255, 90)), light = 0.3 },
			},
			burst = {
				{ tex = "vfx_nebula", alt = "vfx_glow", amount = 4, life = NR(0.9, 1.3), size = 1.2, grow = 1.6, speed = NR(1, 2), color = cs(rgb(150, 120, 255), rgb(60, 40, 140)), alpha = 0.45 },
				{ tex = "vfx_star4", amount = 16, life = NR(0.5, 0.9), size = 0.4, speed = NR(4, 8), drag = 4, at = "head", color = cs(WHITE, rgb(255, 230, 120)) },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(160, 255, 90)), alpha = 0.25 },
			},
		}

		-- Supreme ------------------------------------------------------------------------------------------------------------

		S.CrownQuetzal = { -- a regal hover: slow wing beats, the streamers rippling behind and a proud look round under the turning crown and halos; trick: a rising spiral that sheds rainbow feathers
			tier = 12,
			trick = "rainbow ascent",
			dur = 2.2,
			burstAt = 0.6,
			idle = function(h: Data, t: number, a: number): CFrame
				local w = t * 1.3
				h.spin += (1.2 * t) % PI2
				h.wingR += 0.15 * math.sin(w * 2) * a
				h.tailY += 0.25 * math.sin(w) * a
				h.tailP += 0.1 * math.sin(w * 2 + 1) * a
				h.headY += 0.25 * steps(t, 3, OWL_LOOK, 0.4) * a
				return CFrame.new(0, h.h * 0.04 * math.sin(w) * a, 0) * CFrame.Angles(0.04 * math.sin(w) * a, 0, 0)
			end,
			play = function(h: Data, u: number): CFrame
				local e = bell(u)
				h.spin += 14 * e
				h.wingR += 0.6 * math.sin(u * 40) * e
				h.tailY += 0.5 * math.sin(u * 20) * e
				h.headP += 0.25 * e
				return CFrame.new(0, h.h * 0.6 * arc(seg(u, 0.05, 0.95)), 0) * CFrame.Angles(0, smooth(seg(u, 0.1, 0.9)) * PI2 * 2, 0)
			end,
			aura = {
				{ tex = "vfx_feather", amount = 0.3, life = NR(1.6, 2.2), size = 0.3, speed = NR(0.2, 0.5), accel = V(0, -0.5, 0), spin = NR(-90, 90), color = RAINBOW, light = 0.4 },
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.5), size = 0.28, at = "head", color = cs(WHITE, rgb(255, 206, 90)) },
			},
			burst = {
				{ tex = "vfx_feather", alt = "vfx_streak", amount = 12, life = NR(0.9, 1.4), size = 0.45, speed = NR(3, 6), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = RAINBOW, light = 0.5 },
				{ tex = "vfx_star4", amount = 16, life = NR(0.6, 1), size = 0.45, speed = NR(5, 8), drag = 4, at = "head", color = cs(WHITE, rgb(255, 206, 90)) },
				{ tex = "vfx_ring", amount = 1, life = NR(0.7, 0.7), size = 2, grow = 3, flat = true, at = "feet", color = RAINBOW, alpha = 0.2 },
			},
		}

		-- Secret -------------------------------------------------------------------------------------------------------------

		S.RunetailSquirrel = { -- a perky squirrel: quick look-rounds, ear flicks and the comet tail flicking green fire; trick: a comet leap with a flip that lands in a burst of runes
			tier = 13,
			trick = "comet leap",
			dur = 1.8,
			burstAt = 0.72,
			idle = function(h: Data, t: number, a: number): CFrame
				h.headY += 0.35 * steps(t, 1.5, OWL_LOOK, 0.1) * a
				h.earR += 0.3 * pulse(t + 0.5, 2.1, 0.15) * a
				h.tailY += 0.2 * math.sin(t * 1.5) * a
				h.tailP += 0.25 * pulse(t + 1.1, 2.9, 0.3) * a
				return CFrame.new(0, h.h * 0.02 * pulse(t + 0.2, 2.9, 0.3) * a, 0)
			end,
			play = function(h: Data, u: number): CFrame
				local e = bell(u)
				h.tailP += 0.5 * e
				h.tailY += 0.4 * math.sin(u * 24) * e
				h.earR += 0.4 * e
				return CFrame.new(0, h.h * 0.8 * arc(seg(u, 0.15, 0.75)), 0) * about(h.h * 0.45, 0, -smooth(seg(u, 0.2, 0.7)) * PI2, 0, 0)
			end,
			aura = {
				{ tex = "vfx_ember", alt = "vfx_spark", amount = 0.6, life = NR(0.6, 1), size = 0.22, speed = NR(0.5, 1.2), spread = Vector2.new(25, 25), color = cs(rgb(200, 255, 210), rgb(140, 255, 170)) },
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(1, 1.5), size = 0.26, color = cs(WHITE, rgb(255, 250, 214)) },
			},
			burst = {
				{ tex = "vfx_flame_fb", alt = "vfx_glow", book = "loop", amount = 8, life = NR(0.4, 0.7), size = 0.7, grow = 0.6, speed = NR(4, 7), spread = Vector2.new(30, 30), drag = 3, color = cs(rgb(200, 255, 210), rgb(84, 214, 130)), alpha = 0.2 },
				{ tex = "vfx_shard", alt = "vfx_star4", amount = 12, life = NR(0.5, 0.9), size = 0.35, speed = NR(4, 7), drag = 3, spin = NR(-180, 180), color = cs(rgb(255, 252, 214), rgb(140, 255, 170)) },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(140, 255, 170)), alpha = 0.25 },
			},
		}

		-- Section 15 (Starsea Lagoon), Day 18 wave 3: paste into src/client/Pets/PetStyles.luau under the matching rarity headings.
		-- Handles driven (all exist in the built sculpts, tools/art/pets11/s15.py): BubblePuffer FinL/FinR (wingR), Tail (no
		-- Head: its face is on the Body); TidepoolPlatypus Head (the coral crown is on it), Tail; DeepjawCroc Head, Jaw, Tail,
		-- Halo (spin); LanceSwordfish Head, WingL/WingR (fins of light), Tail, Halo (spin); CoralFlamingo Head (with the S
		-- neck), WingL/WingR, Tail (its Star has no ROLE: "orbit" Motion only); WishingStarfish ArmL/ArmR (its two upper arms),
		-- Ring (the water loop, spin; no Head); HarlequinShrimp Head, EarL/EarR (eye stalks), ArmL/ArmR (clubs), Tail (Planet
		-- has no ROLE: "orbit" Motion only); SunrayLionfish Head, FinL/FinR (wingR), Tail, Crown and Halo (spin; Halo2 has no
		-- ROLE, it turns by its own "spin" Motion); SirenManatee Head, FinL/FinR (flippers, wingR), Tail. Leg parts are
		-- LegFL.. / LegL.. (no ROLE), so legsP is not used.

		-- Legendary ----------------------------------------------------------------------------------------------------------

		S.BubblePuffer = { -- bobbing in its bubble with little fins fluttering and the tail fanning; trick: a somersault inside the bubble
			tier = 5,
			trick = "bubble roll",
			dur = 1.8,
			burstAt = 0.55,
			idle = function(h: Data, t: number, a: number): CFrame
				local s = math.sin(t * 1.4)
				h.wingR += (0.15 + 0.2 * math.sin(t * 9)) * a
				h.tailY += 0.35 * math.sin(t * 3.2) * a
				return CFrame.new(0, h.h * 0.03 * s * a, 0) * about(h.h * 0.5, 0, 0.05 * math.sin(t * 0.9) * a, 0.1 * math.sin(t * 0.6) * a, 0.04 * s * a)
			end,
			play = function(h: Data, u: number): CFrame
				local e = bell(u)
				h.wingR += 0.6 * math.sin(u * 50) * e
				h.tailY += 0.6 * math.sin(u * 35) * e
				return CFrame.new(0, h.h * 0.2 * arc(seg(u, 0.05, 0.9)), 0) * about(h.h * 0.5, 0, -smooth(seg(u, 0.1, 0.85)) * PI2, 0, 0)
			end,
			aura = {
				{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.5, life = NR(1.4, 2), size = 0.26, grow = 1.3, speed = NR(0.3, 0.6), accel = V(0, 0.6, 0), color = cs(WHITE, rgb(124, 232, 222)), alpha = 0.3 },
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.35, life = NR(1, 1.5), size = 0.24, color = cs(WHITE, rgb(170, 120, 255)) },
			},
			burst = {
				{ tex = "vfx_bubble", alt = "vfx_glow", amount = 16, life = NR(0.6, 1.1), size = 0.4, grow = 1.4, speed = NR(3, 6), drag = 2, accel = V(0, 3, 0), color = cs(WHITE, rgb(124, 232, 222)), alpha = 0.25 },
				{ tex = "vfx_spark", amount = 10, life = NR(0.3, 0.6), size = 0.3, speed = NR(6, 9), drag = 5, color = cs(WHITE, rgb(170, 120, 255)) },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(124, 232, 222)), alpha = 0.25 },
			},
		}

		-- Mythic -------------------------------------------------------------------------------------------------------------

		S.TidepoolPlatypus = { -- a waddle with the bill nosing about and the paddle tail swaying under its pearl; trick: rears up and slaps the tail down in a splash
			tier = 6,
			trick = "tail slap",
			dur = 1.8,
			burstAt = 0.55,
			idle = function(h: Data, t: number, a: number): CFrame
				local s = math.sin(t * 2)
				h.headY += 0.12 * math.sin(t * 0.8) * a
				h.headP += 0.06 * math.sin(t * 1.6) * a
				h.tailY += 0.25 * math.sin(t * 1.5) * a
				h.tailP += 0.1 * math.max(0, math.sin(t * 0.7)) * a
				return CFrame.new(0, h.h * 0.01 * math.abs(s) * a, 0) * CFrame.Angles(0, 0, 0.04 * s * a)
			end,
			play = function(h: Data, u: number): CFrame
				local lift = smooth(seg(u, 0, 0.4)) * (1 - smooth(seg(u, 0.5, 0.6)))
				local slap = seg(u, 0.5, 0.6) * (1 - smooth(seg(u, 0.75, 1)))
				h.tailP += 0.9 * lift - 0.3 * slap
				h.headP += 0.3 * lift
				return CFrame.new(0, h.h * 0.12 * arc(seg(u, 0.3, 0.6)), 0) * about(0, h.len * 0.3, 0.2 * lift - 0.05 * slap, 0, 0)
			end,
			aura = {
				{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.35, life = NR(1.2, 1.8), size = 0.22, grow = 1.3, speed = NR(0.3, 0.6), accel = V(0, 0.5, 0), color = cs(WHITE, rgb(120, 220, 240)), alpha = 0.3 },
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.35, life = NR(1, 1.5), size = 0.24, color = cs(WHITE, rgb(255, 240, 170)) },
			},
			burst = {
				{ tex = "vfx_raindrop", amount = 18, life = NR(0.5, 0.9), size = 0.35, speed = NR(5, 8), drag = 2, accel = V(0, -12, 0), color = cs(WHITE, rgb(120, 220, 240)) },
				{ tex = "vfx_bubble", alt = "vfx_glow", amount = 10, life = NR(0.6, 1), size = 0.35, grow = 1.4, speed = NR(2, 4), drag = 2, accel = V(0, 3, 0), color = cs(WHITE, rgb(255, 240, 170)), alpha = 0.25 },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(120, 220, 240)), alpha = 0.25 },
			},
		}

		-- Sacred -------------------------------------------------------------------------------------------------------------

		S.DeepjawCroc = { -- a low lurking sway, the long jaw easing open and the ridged tail sweeping under the turning halo; trick: a lunging jaw snap and a roll
			tier = 7,
			trick = "deep roll",
			dur = 2,
			burstAt = 0.5,
			idle = function(h: Data, t: number, a: number): CFrame
				h.spin += (1.2 * t) % PI2
				h.jaw += 0.12 * pulse(t, 3.6, 0.9) * a
				h.tailY += 0.3 * math.sin(t * 1.1) * a
				h.headY += 0.08 * math.sin(t * 0.6) * a
				return CFrame.Angles(0, 0.04 * math.sin(t * 1.1) * a, 0)
			end,
			play = function(h: Data, u: number): CFrame
				local open = smooth(seg(u, 0, 0.35)) * (1 - seg(u, 0.45, 0.5))
				local lunge = arc(seg(u, 0.3, 0.7))
				h.spin += 6 * bell(u)
				h.jaw += 0.6 * open
				h.headP += 0.25 * open
				h.tailY += 0.6 * math.sin(u * 20) * bell(u)
				return CFrame.new(0, h.h * 0.1 * lunge, -h.len * 0.12 * lunge) * about(h.h * 0.3, 0, 0, 0, smooth(seg(u, 0.55, 0.95)) * PI2)
			end,
			aura = {
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(1, 1.6), size = 0.26, color = cs(WHITE, rgb(90, 240, 255)) },
				{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.25, life = NR(1.2, 1.8), size = 0.22, grow = 1.3, speed = NR(0.2, 0.5), accel = V(0, 0.5, 0), color = cs(WHITE, rgb(200, 230, 150)), alpha = 0.3 },
			},
			burst = {
				{ tex = "vfx_shock_fb", amount = 1, life = NR(0.35, 0.35), size = 1.6, grow = 2.5, at = "head", color = cs(WHITE, rgb(90, 240, 255)), alpha = 0.3 },
				{ tex = "vfx_raindrop", amount = 14, life = NR(0.5, 0.9), size = 0.35, speed = NR(5, 8), drag = 2, accel = V(0, -12, 0), color = cs(WHITE, rgb(90, 240, 255)) },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(255, 238, 160)), alpha = 0.25 },
			},
		}

		-- Divine -------------------------------------------------------------------------------------------------------------

		S.LanceSwordfish = { -- a fast glide with the tail beating, fins of light breathing and the sail held high under the halo; trick: a lance dash that corkscrews
			tier = 8,
			trick = "lance dash",
			dur = 1.9,
			burstAt = 0.5,
			idle = function(h: Data, t: number, a: number): CFrame
				local w = t * 1.8
				h.spin += (1.2 * t) % PI2
				h.tailY += 0.35 * math.sin(w * 2) * a
				h.wingR += 0.2 * math.sin(w) * a
				h.headP += 0.04 * math.sin(w * 0.5) * a
				return CFrame.new(0, h.h * 0.04 * math.sin(w * 0.5) * a, 0) * CFrame.Angles(0.04 * math.sin(w * 0.5) * a, 0.08 * math.sin(w) * a, 0)
			end,
			play = function(h: Data, u: number): CFrame
				local e = bell(u)
				local dash = smooth(seg(u, 0.15, 0.55)) * (1 - smooth(seg(u, 0.6, 1)))
				h.spin += 8 * e
				h.tailY += 0.7 * math.sin(u * 45) * e
				h.wingR += 0.6 * e
				return CFrame.new(0, h.h * 0.15 * e, -h.len * 0.25 * dash) * CFrame.Angles(0, 0, smooth(seg(u, 0.15, 0.6)) * PI2)
			end,
			aura = {
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.6), size = 0.28, color = cs(WHITE, rgb(255, 240, 150)) },
				{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.3, life = NR(1.2, 1.8), size = 0.22, grow = 1.3, speed = NR(0.3, 0.6), accel = V(0, 0.5, 0), color = cs(WHITE, rgb(120, 170, 255)), alpha = 0.3 },
			},
			burst = {
				{ tex = "vfx_spark", amount = 12, life = NR(0.3, 0.5), size = 0.4, speed = NR(8, 12), drag = 4, color = cs(WHITE, rgb(255, 240, 150)) },
				{ tex = "vfx_star4", amount = 14, life = NR(0.5, 0.9), size = 0.42, speed = NR(5, 8), drag = 4, color = cs(WHITE, rgb(70, 130, 255)) },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(255, 240, 150)), alpha = 0.25 },
			},
		}

		-- Celestial ----------------------------------------------------------------------------------------------------------

		S.CoralFlamingo = { -- a tall slow sway, the S neck gazing about, wings resting and the coral tail swaying under its star; trick: opens its starry wings and pirouettes
			tier = 9,
			trick = "coral pirouette",
			dur = 2.1,
			burstAt = 0.55,
			idle = function(h: Data, t: number, a: number): CFrame
				local s = math.sin(t * 0.9)
				h.headY += 0.15 * s * a
				h.headP += 0.08 * math.sin(t * 1.7) * a
				h.wingR += 0.08 * pulse(t, 3.4, 0.5) * a
				h.tailY += 0.2 * math.sin(t * 1.3) * a
				return about(0, 0, 0, 0, 0.025 * s * a)
			end,
			play = function(h: Data, u: number): CFrame
				local open = smooth(seg(u, 0, 0.25)) * (1 - smooth(seg(u, 0.8, 1)))
				h.wingR += 0.9 * open + 0.2 * math.sin(u * 30) * open
				h.headP += 0.3 * open
				h.tailY += 0.4 * math.sin(u * 20) * open
				return CFrame.new(0, h.h * 0.12 * arc(seg(u, 0.2, 0.8)), 0) * CFrame.Angles(0, smooth(seg(u, 0.2, 0.8)) * PI2, 0)
			end,
			aura = {
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.6), size = 0.28, color = cs(WHITE, rgb(255, 214, 110)) },
				{ tex = "vfx_petal", amount = 0.2, life = NR(1.4, 2), size = 0.24, speed = NR(0.2, 0.4), accel = V(0, -0.3, 0), color = cs(rgb(255, 130, 160), rgb(255, 116, 104)) },
			},
			burst = {
				{ tex = "vfx_star4", amount = 20, life = NR(0.6, 1.1), size = 0.45, speed = NR(5, 9), drag = 4, color = cs(WHITE, rgb(255, 214, 110)) },
				{ tex = "vfx_feather", amount = 10, life = NR(0.8, 1.2), size = 0.4, speed = NR(3, 5), drag = 2, accel = V(0, -2, 0), color = cs(rgb(255, 130, 160), rgb(255, 236, 230)) },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(255, 214, 110)), alpha = 0.25 },
			},
		}

		-- Eternal ------------------------------------------------------------------------------------------------------------

		S.WishingStarfish = { -- a happy rocking sway with the upper arms waving while its ring of water turns; trick: a wishing cartwheel
			tier = 10,
			trick = "wishing cartwheel",
			dur = 2,
			burstAt = 0.6,
			idle = function(h: Data, t: number, a: number): CFrame
				local s = math.sin(t * 1.5)
				h.spin += (1.0 * t) % PI2
				h.armP += 0.2 * math.sin(t * 2.4) * a
				h.armAlt += 0.25 * pulse(t, 2.6, 0.8) * a
				return about(h.h * 0.45, 0, 0, 0, 0.1 * s * a)
			end,
			play = function(h: Data, u: number): CFrame
				local e = bell(u)
				h.spin += smooth(u) * PI2 * 2
				h.armP += 0.6 * e
				return CFrame.new(h.h * 0.2 * math.sin(u * PI), h.h * 0.14 * arc(seg(u, 0.1, 0.9)), 0) * about(h.h * 0.45, 0, 0, 0, -smooth(seg(u, 0.1, 0.9)) * PI2)
			end,
			aura = {
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.5, life = NR(1, 1.6), size = 0.28, color = cs(WHITE, rgb(255, 236, 170)) },
				{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.4, life = NR(1.2, 1.8), size = 0.22, grow = 1.3, speed = NR(0.3, 0.6), accel = V(0, 0.5, 0), color = cs(WHITE, rgb(90, 240, 255)), alpha = 0.3 },
				{ tex = "vfx_wisp", amount = 0.2, life = NR(1.2, 1.8), size = 0.4, speed = NR(0.2, 0.4), at = "feet", color = cs(rgb(96, 226, 246)), alpha = 0.5 },
			},
			burst = {
				{ tex = "vfx_star4", amount = 22, life = NR(0.6, 1.1), size = 0.45, speed = NR(5, 9), drag = 4, color = cs(WHITE, rgb(255, 236, 170)) },
				{ tex = "vfx_raindrop", amount = 14, life = NR(0.5, 0.9), size = 0.35, speed = NR(4, 7), drag = 2, accel = V(0, -10, 0), color = cs(WHITE, rgb(90, 240, 255)) },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.6, grow = 3.5, flat = true, at = "feet", color = cs(rgb(90, 240, 255)), alpha = 0.25 },
			},
		}

		-- Cosmic -------------------------------------------------------------------------------------------------------------

		S.HarlequinShrimp = { -- a twitchy crouch, eye stalks flicking, clubs cocked and the fan tail flicking under its two planets; trick: a flurry of club punches
			tier = 11,
			trick = "club flurry",
			dur = 1.8,
			burstAt = 0.5,
			idle = function(h: Data, t: number, a: number): CFrame
				h.earR += (0.1 * math.sin(t * 2.6) + 0.35 * pulse(t + 0.7, 2.9, 0.2)) * a
				h.armP += 0.1 * pulse(t, 3.3, 0.25) * a
				h.tailY += 0.15 * math.sin(t * 1.4) * a
				h.tailP += 0.15 * pulse(t + 1.1, 4.1, 0.3) * a
				h.headR += 0.08 * math.sin(t * 0.8) * a
				return CFrame.new(0, h.h * 0.01 * math.abs(math.sin(t * 4)) * a, 0)
			end,
			play = function(h: Data, u: number): CFrame
				local on = smooth(seg(u, 0, 0.15)) * (1 - smooth(seg(u, 0.8, 1)))
				h.armP += 0.5 * on
				h.armAlt += 0.7 * math.sin(u * 60) * on
				h.earR += 0.4 * on
				h.tailP += 0.3 * on
				return CFrame.new(0, h.h * 0.15 * arc(seg(u, 0.75, 1)), -h.len * 0.05 * math.abs(math.sin(u * 30)) * on)
			end,
			aura = {
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.5, life = NR(1, 1.6), size = 0.26, color = cs(WHITE, rgb(255, 250, 224)) },
				{ tex = "vfx_nebula", amount = 0.15, life = NR(1.6, 2.4), size = 0.6, grow = 1.4, speed = NR(0.1, 0.3), color = cs(rgb(62, 32, 118), rgb(150, 240, 96)), alpha = 0.6 },
			},
			burst = {
				{ tex = "vfx_shock_fb", amount = 1, life = NR(0.35, 0.35), size = 1.4, grow = 2.5, at = "head", color = cs(WHITE, rgb(255, 140, 50)), alpha = 0.3 },
				{ tex = "vfx_spark", amount = 16, life = NR(0.3, 0.6), size = 0.3, speed = NR(6, 10), drag = 5, color = cs(WHITE, rgb(255, 140, 50)) },
				{ tex = "vfx_star4", amount = 14, life = NR(0.5, 0.9), size = 0.4, speed = NR(4, 7), drag = 3, color = cs(WHITE, rgb(150, 240, 96)) },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(150, 240, 96)), alpha = 0.25 },
			},
		}

		-- Supreme ------------------------------------------------------------------------------------------------------------

		S.SunrayLionfish = { -- a regal hover, fin fans breathing and the tail sweeping under its crown and two turning halos; trick: flares every fan and spins in a sunburst
			tier = 12,
			trick = "sunburst",
			dur = 2.2,
			burstAt = 0.55,
			idle = function(h: Data, t: number, a: number): CFrame
				local w = t * 1.2
				h.spin += (1.2 * t) % PI2
				h.wingR += (0.12 + 0.12 * math.sin(w * 1.5)) * a
				h.tailY += 0.3 * math.sin(w * 1.8) * a
				h.headP += 0.04 * math.sin(w) * a
				return CFrame.new(0, h.h * 0.04 * math.sin(w * 0.8) * a, 0) * CFrame.Angles(0, 0.1 * math.sin(w * 0.5) * a, 0.03 * math.sin(w) * a)
			end,
			play = function(h: Data, u: number): CFrame
				local flare = smooth(seg(u, 0, 0.3)) * (1 - smooth(seg(u, 0.8, 1)))
				h.spin += 10 * smooth(u)
				h.wingR += 0.8 * flare
				h.tailY += 0.4 * math.sin(u * 30) * flare
				return CFrame.new(0, h.h * 0.25 * arc(seg(u, 0.1, 0.9)), 0) * CFrame.Angles(0, smooth(seg(u, 0.2, 0.85)) * PI2, 0)
			end,
			aura = {
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.55, life = NR(1, 1.6), size = 0.28, color = RAINBOW },
				{ tex = "vfx_glow", amount = 0.2, life = NR(1.2, 1.8), size = 0.5, grow = 1.5, speed = NR(0.2, 0.5), accel = V(0, 0.4, 0), at = "head", color = cs(rgb(255, 206, 90)), alpha = 0.6 },
				{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.25, life = NR(1.2, 1.8), size = 0.22, grow = 1.3, speed = NR(0.3, 0.6), accel = V(0, 0.5, 0), color = cs(WHITE, rgb(250, 246, 238)), alpha = 0.3 },
			},
			burst = {
				{ tex = "vfx_star4", amount = 24, life = NR(0.6, 1.1), size = 0.45, speed = NR(6, 10), drag = 4, color = RAINBOW },
				{ tex = "vfx_shock_fb", amount = 1, life = NR(0.4, 0.4), size = 2, grow = 2.5, color = cs(WHITE, rgb(255, 206, 90)), alpha = 0.3 },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.6, grow = 3.5, flat = true, at = "feet", color = cs(rgb(255, 206, 90)), alpha = 0.25 },
			},
		}

		-- Secret -------------------------------------------------------------------------------------------------------------

		S.SirenManatee = { -- a dreamy float, flippers paddling, the veil tail swaying and a slow head sway over its great pearl; trick: a singing twirl in a rise of bubbles
			tier = 13,
			trick = "siren song",
			dur = 2.3,
			burstAt = 0.55,
			idle = function(h: Data, t: number, a: number): CFrame
				local s = math.sin(t * 1.1)
				h.wingR += 0.2 * math.sin(t * 2) * a
				h.tailY += 0.3 * math.sin(t * 1.3) * a
				h.headR += 0.07 * s * a
				h.headP += 0.04 * math.sin(t * 0.7) * a
				return CFrame.new(0, h.h * 0.04 * math.sin(t * 1.2) * a, 0) * CFrame.Angles(0, 0, 0.03 * s * a)
			end,
			play = function(h: Data, u: number): CFrame
				local e = bell(u)
				h.headP += 0.3 * e
				h.wingR += 0.5 * e + 0.2 * math.sin(u * 25) * e
				h.tailY += 0.5 * math.sin(u * 18) * e
				return CFrame.new(0, h.h * 0.2 * arc(seg(u, 0.1, 0.9)), 0) * CFrame.Angles(0, smooth(seg(u, 0.15, 0.85)) * PI2, 0)
			end,
			aura = {
				{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.5, life = NR(1.4, 2), size = 0.26, grow = 1.3, speed = NR(0.3, 0.6), accel = V(0, 0.6, 0), color = cs(WHITE, rgb(190, 240, 255)), alpha = 0.3 },
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(1, 1.5), size = 0.24, color = cs(WHITE, rgb(255, 170, 200)) },
				{ tex = "vfx_glow", amount = 0.2, life = NR(1.2, 1.8), size = 0.5, grow = 1.5, speed = NR(0.2, 0.5), accel = V(0, 0.4, 0), color = cs(rgb(255, 236, 150)), alpha = 0.6 },
			},
			burst = {
				{ tex = "vfx_heart", amount = 10, life = NR(0.8, 1.2), size = 0.4, speed = NR(2, 4), drag = 2, accel = V(0, 3, 0), at = "head", color = cs(WHITE, rgb(255, 170, 200)) },
				{ tex = "vfx_bubble", alt = "vfx_glow", amount = 16, life = NR(0.6, 1.1), size = 0.4, grow = 1.4, speed = NR(3, 6), drag = 2, accel = V(0, 3, 0), color = cs(WHITE, rgb(190, 240, 255)), alpha = 0.25 },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.6, grow = 3.5, flat = true, at = "feet", color = cs(rgb(255, 236, 150)), alpha = 0.25 },
			},
		}

		-- Section 16 (First Light), Day 18 wave 3: paste into src/client/Pets/PetStyles.luau under the matching rarity headings.
		-- Handles driven (all exist in the built sculpts, tools/art/pets11/s16.py): DaybreakSunfish FinL/FinR (wingR), Tail (no
		-- Head: its face is on the Body); EarthdiverBeaver Head (the sprout crown is on it), EarL/EarR, Tail (the seedling is on
		-- it); LoomSpider Head, Halo (spin; the web is on the Body); NectarHummingbird Head, WingL/WingR, Tail, Halo (spin);
		-- DawnFalcon Head (the sun disc is on it), WingL/WingR, Tail (its Star has no ROLE: "orbit" Motion only); StarhopKangaroo
		-- Head, EarL/EarR, ArmL/ArmR, Tail, Ring (the loop of light round the tail tip, spin; the joey is on the Body);
		-- SunbaskIguana Head (the sun throat flap is on it), Tail (Planet has no ROLE: "orbit" Motion only); RadiantLlama Head
		-- (with the long neck, collar and bell), EarL/EarR, Tail, Crown and Halo (spin; Halo2 has no ROLE, it turns by its own
		-- "spin" Motion); SunScarab Head, EarL/EarR (antennae), Core (the newborn sun, spin). Leg parts are LegFL.. / LegL.. /
		-- Shin.. (no ROLE), so legsP is not used.

		-- Legendary ----------------------------------------------------------------------------------------------------------

		S.DaybreakSunfish = { -- a sleepy upright hover, the little fins sculling and the rudder tail sweeping as it drifts round; trick: spins like a tossed coin into the sunrise
			tier = 5,
			trick = "coin spin",
			dur = 1.8,
			burstAt = 0.55,
			idle = function(h: Data, t: number, a: number): CFrame
				local s = math.sin(t * 1.1)
				h.wingR += (0.2 + 0.15 * math.sin(t * 7)) * a
				h.tailY += 0.3 * math.sin(t * 1.6) * a
				return CFrame.new(0, h.h * 0.03 * s * a, 0) * CFrame.Angles(0, 0.15 * math.sin(t * 0.4) * a, 0.05 * s * a)
			end,
			play = function(h: Data, u: number): CFrame
				local e = bell(u)
				h.wingR += 0.6 * math.sin(u * 40) * e
				h.tailY += 0.5 * math.sin(u * 30) * e
				return CFrame.new(0, h.h * 0.2 * arc(seg(u, 0.05, 0.9)), 0) * about(h.h * 0.5, 0, 0, smooth(seg(u, 0.1, 0.85)) * 2 * PI2, 0)
			end,
			aura = {
				{ tex = "vfx_glow", amount = 0.25, life = NR(1.2, 1.8), size = 0.6, grow = 1.4, speed = NR(0.1, 0.3), accel = V(0, 0.3, 0), color = cs(rgb(255, 236, 186)), alpha = 0.6 },
				{ tex = "vfx_bubble", alt = "vfx_glow", amount = 0.3, life = NR(1.4, 2), size = 0.22, grow = 1.3, speed = NR(0.3, 0.6), accel = V(0, 0.5, 0), color = cs(WHITE, rgb(120, 160, 255)), alpha = 0.3 },
			},
			burst = {
				{ tex = "vfx_burst_fb", alt = "vfx_glow", book = "once", amount = 1, life = NR(0.5, 0.6), size = 2.2, grow = 1.5, color = cs(rgb(255, 250, 230), rgb(255, 214, 110)), alpha = 0.15 },
				{ tex = "vfx_star4", amount = 14, life = NR(0.5, 0.9), size = 0.4, speed = NR(5, 8), drag = 4, color = cs(WHITE, rgb(255, 214, 110)) },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(120, 160, 255)), alpha = 0.25 },
			},
		}

		-- Mythic -------------------------------------------------------------------------------------------------------------

		S.EarthdiverBeaver = { -- a busy sniff with the head bobbing, ears flicking and the paddle tail sweeping its seedling about; trick: slaps the tail and dives into the ground, popping up in a spray of earth and leaves
			tier = 6,
			trick = "earth dive",
			dur = 1.9,
			burstAt = 0.6,
			idle = function(h: Data, t: number, a: number): CFrame
				local s = math.sin(t * 1.5)
				h.headP += 0.08 * math.sin(t * 3.2) * pulse(t, 2.4, 0.6) * a
				h.headY += 0.15 * math.sin(t * 0.7) * a
				h.earR += 0.3 * pulse(t + 0.6, 2.2, 0.18) * a
				h.tailY += 0.25 * math.sin(t * 1.3) * a
				h.tailP += 0.08 * math.max(0, s) * a
				return CFrame.new(0, h.h * 0.01 * math.abs(s) * a, 0) * CFrame.Angles(0, 0, 0.03 * s * a)
			end,
			play = function(h: Data, u: number): CFrame
				local slap = seg(u, 0.05, 0.2) * (1 - seg(u, 0.25, 0.35))
				local dive = arc(seg(u, 0.3, 0.6))
				local pop = arc(seg(u, 0.6, 0.85))
				h.tailP += 0.8 * slap
				h.headP += -0.4 * dive + 0.3 * pop
				h.earR += 0.5 * pop
				return CFrame.new(0, -h.h * 0.35 * dive + h.h * 0.2 * pop, 0) * about(0, -h.len * 0.3, -0.35 * dive, 0, 0)
			end,
			aura = {
				{ tex = "vfx_petal", alt = "vfx_spark", amount = 0.35, life = NR(1.2, 1.8), size = 0.24, speed = NR(0.3, 0.6), accel = V(0, -0.4, 0), spin = NR(-90, 90), color = cs(rgb(150, 240, 120), rgb(90, 200, 70)), light = 0.4 },
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.35, life = NR(1, 1.5), size = 0.24, color = cs(WHITE, rgb(130, 230, 110)) },
			},
			burst = {
				{ tex = "vfx_dust", amount = 16, life = NR(0.6, 1), size = 0.6, grow = 1.6, speed = NR(3, 6), drag = 3, accel = V(0, -4, 0), at = "feet", color = cs(rgb(186, 128, 82), rgb(120, 84, 56)), alpha = 0.3 },
				{ tex = "vfx_petal", alt = "vfx_spark", amount = 10, life = NR(0.9, 1.4), size = 0.32, speed = NR(3, 5), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(rgb(150, 240, 120), rgb(90, 200, 70)), light = 0.4 },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(130, 230, 110)), alpha = 0.25 },
			},
		}

		-- Sacred -------------------------------------------------------------------------------------------------------------

		S.LoomSpider = { -- a low patient sway at its golden web, curious head tilts and the halo turning; trick: rears up, weaves a loop of gold thread round itself and settles
			tier = 7,
			trick = "golden weave",
			dur = 2,
			burstAt = 0.6,
			idle = function(h: Data, t: number, a: number): CFrame
				local s = math.sin(t * 0.9)
				h.spin += (1.2 * t) % PI2
				h.headR += 0.1 * math.sin(t * 0.6) * a
				h.headY += 0.12 * math.sin(t * 0.45) * a
				h.headP += 0.05 * pulse(t, 3, 0.3) * a
				return CFrame.new(0, h.h * 0.01 * math.sin(t * 1.8) * a, 0) * CFrame.Angles(0, 0.05 * s * a, 0.03 * s * a)
			end,
			play = function(h: Data, u: number): CFrame
				local rear = smooth(seg(u, 0, 0.3)) * (1 - smooth(seg(u, 0.75, 1)))
				h.spin += 14 * bell(u)
				h.headP += 0.3 * rear
				h.headR += 0.15 * math.sin(u * 18) * rear
				return CFrame.new(0, h.h * 0.08 * rear, 0) * about(0, h.len * 0.3, 0.3 * rear, smooth(seg(u, 0.3, 0.8)) * PI2, 0)
			end,
			aura = {
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.6), size = 0.26, color = cs(WHITE, rgb(255, 214, 110)) },
				{ tex = "vfx_spark", amount = 0.3, life = NR(1.2, 1.8), size = 0.18, speed = NR(0.1, 0.3), accel = V(0, 0.2, 0), color = cs(rgb(255, 214, 110), rgb(120, 100, 220)) },
			},
			burst = {
				{ tex = "vfx_vortex", alt = "vfx_ring", amount = 1, life = NR(0.8, 0.8), size = 2.2, grow = 2.5, flat = true, spin = NR(180, 240), at = "feet", color = cs(rgb(255, 214, 110)), alpha = 0.2 },
				{ tex = "vfx_spark", amount = 18, life = NR(0.5, 0.9), size = 0.35, speed = NR(5, 8), drag = 4, color = cs(WHITE, rgb(255, 214, 110)) },
				{ tex = "vfx_star4", amount = 8, life = NR(0.6, 1), size = 0.4, speed = NR(2, 4), drag = 2, accel = V(0, 3, 0), at = "head", color = cs(WHITE, rgb(120, 100, 220)) },
			},
		}

		-- Divine -------------------------------------------------------------------------------------------------------------

		S.NectarHummingbird = { -- a buzzing hover on blurred wings of light, darting head turns, tail flicks and the halo turning; trick: zips side to side and loops round a flower burst
			tier = 8,
			trick = "nectar zip",
			dur = 1.8,
			burstAt = 0.6,
			idle = function(h: Data, t: number, a: number): CFrame
				local s = math.sin(t * 2.2)
				h.spin += (1.2 * t) % PI2
				h.wingR += (0.25 + 0.25 * math.abs(math.sin(t * 45))) * a
				h.headY += steps(t, 1.2, { 0, 0.25, -0.2, 0.1 }, 0.08) * a
				h.tailP += 0.12 * pulse(t + 0.4, 1.7, 0.2) * a
				return CFrame.new(h.h * 0.02 * math.sin(t * 0.7) * a, h.h * 0.025 * s * a, 0) * CFrame.Angles(0.04 * s * a, 0, 0)
			end,
			play = function(h: Data, u: number): CFrame
				local e = bell(u)
				local zip = math.sin(seg(u, 0, 0.45) * PI2 * 2)
				h.spin += 14 * e
				h.wingR += 0.5 * math.abs(math.sin(u * 80)) * e
				h.tailP += 0.3 * e
				return CFrame.new(h.h * 0.3 * zip * (1 - seg(u, 0.45, 0.5)), h.h * 0.15 * arc(seg(u, 0.45, 0.95)), 0) * about(h.h * 0.5, 0, -smooth(seg(u, 0.5, 0.95)) * PI2, 0, 0)
			end,
			aura = {
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.5), size = 0.26, color = cs(WHITE, rgb(190, 80, 255)) },
				{ tex = "vfx_glow", amount = 0.25, life = NR(0.8, 1.2), size = 0.5, grow = 1.4, speed = NR(0.1, 0.3), color = cs(rgb(214, 255, 242), rgb(30, 200, 150)), alpha = 0.6 },
			},
			burst = {
				{ tex = "vfx_petal", alt = "vfx_spark", amount = 14, life = NR(0.9, 1.4), size = 0.34, speed = NR(3, 6), drag = 3, accel = V(0, -1.5, 0), spin = NR(-150, 150), color = cs(rgb(255, 170, 230), rgb(190, 80, 255)), light = 0.4 },
				{ tex = "vfx_star4", amount = 14, life = NR(0.5, 0.9), size = 0.4, speed = NR(5, 8), drag = 4, color = cs(WHITE, rgb(30, 200, 150)) },
				{ tex = "vfx_ring", amount = 1, life = NR(0.45, 0.45), size = 1.4, grow = 3.5, flat = true, at = "feet", color = cs(rgb(190, 80, 255)), alpha = 0.25 },
			},
		}

		-- Celestial ----------------------------------------------------------------------------------------------------------

		S.DawnFalcon = { -- wings held high in a slow hover, a sharp head scan under its sun disc and the tail fanning while its star circles; trick: climbs, then stoops in a blazing dive and flares back up
			tier = 9,
			trick = "sun stoop",
			dur = 2,
			burstAt = 0.62,
			idle = function(h: Data, t: number, a: number): CFrame
				local s = math.sin(t * 1.3)
				h.wingR += (0.15 + 0.2 * math.sin(t * 2.6)) * a
				h.headY += steps(t, 2.2, { 0, 0.3, 0.3, -0.3, 0 }, 0.15) * a
				h.headP += 0.05 * math.sin(t * 1.7) * a
				h.tailP += 0.1 * math.sin(t * 1.3) * a
				return CFrame.new(0, h.h * 0.02 * s * a, 0) * CFrame.Angles(0.03 * s * a, 0, 0)
			end,
			play = function(h: Data, u: number): CFrame
				local climb = smooth(seg(u, 0, 0.35))
				local dive = smooth(seg(u, 0.35, 0.62))
				local back = smooth(seg(u, 0.62, 1))
				h.wingR += 0.9 * climb * (1 - dive) - 0.5 * dive * (1 - back) + 0.3 * math.sin(u * 30) * back * (1 - back)
				h.headP += -0.3 * dive * (1 - back)
				return CFrame.new(0, h.h * (0.35 * climb - 0.35 * dive) * (1 - back), -h.len * 0.2 * dive * (1 - back)) * about(h.h * 0.5, 0, -0.6 * dive * (1 - back), 0, 0)
			end,
			aura = {
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.6), size = 0.28, color = cs(WHITE, rgb(255, 226, 120)) },
				{ tex = "vfx_glow", amount = 0.2, life = NR(1.2, 1.8), size = 0.5, grow = 1.5, speed = NR(0.2, 0.5), accel = V(0, 0.4, 0), at = "head", color = cs(rgb(255, 226, 120)), alpha = 0.6 },
			},
			burst = {
				{ tex = "vfx_burst_fb", alt = "vfx_glow", book = "once", amount = 1, life = NR(0.5, 0.6), size = 2.2, grow = 1.5, at = "head", color = cs(rgb(255, 250, 230), rgb(255, 150, 110)), alpha = 0.15 },
				{ tex = "vfx_feather", alt = "vfx_spark", amount = 10, life = NR(0.9, 1.4), size = 0.4, speed = NR(3, 6), drag = 3, accel = V(0, -1.5, 0), spin = NR(-120, 120), color = cs(rgb(255, 150, 110), rgb(250, 246, 236)) },
				{ tex = "vfx_star4", amount = 16, life = NR(0.6, 1.1), size = 0.45, speed = NR(5, 9), drag = 4, color = cs(WHITE, rgb(255, 226, 120)) },
			},
		}

		-- Eternal ------------------------------------------------------------------------------------------------------------

		S.StarhopKangaroo = { -- a springy sit-up bounce with little boxing arms, ear flicks and the tail tapping while its ring of light loops on; trick: a big star hop that twirls in the air and lands with the joey's star flashing
			tier = 10,
			trick = "star hop",
			dur = 1.9,
			burstAt = 0.7,
			idle = function(h: Data, t: number, a: number): CFrame
				local b = math.abs(math.sin(t * 2.4))
				h.spin += (1.2 * t) % PI2
				h.armAlt += 0.2 * math.sin(t * 2.4) * a
				h.armP += 0.08 * math.sin(t * 4.8) * a
				h.earR += 0.3 * pulse(t + 0.3, 2.6, 0.18) * a
				h.headR += 0.06 * math.sin(t * 1.2) * a
				h.tailP += 0.12 * b * a
				return CFrame.new(0, h.h * 0.025 * b * a, 0) * CFrame.Angles(0, 0, 0.02 * math.sin(t * 1.2) * a)
			end,
			play = function(h: Data, u: number): CFrame
				local crouch = arc(seg(u, 0, 0.2))
				local hop = arc(seg(u, 0.2, 0.7))
				local land = arc(seg(u, 0.7, 0.85))
				h.spin += 16 * bell(u)
				h.armP += 0.8 * hop
				h.earR += 0.5 * hop
				h.tailP += 0.5 * crouch - 0.4 * hop
				return CFrame.new(0, h.h * (0.45 * hop - 0.06 * crouch - 0.04 * land), 0) * CFrame.Angles(0, smooth(seg(u, 0.25, 0.65)) * PI2, 0)
			end,
			aura = {
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.5, life = NR(1, 1.6), size = 0.28, color = cs(WHITE, rgb(255, 214, 110)) },
				{ tex = "vfx_star4", amount = 0.3, life = NR(1.4, 2), size = 0.22, speed = NR(0.1, 0.3), accel = V(0, 0.3, 0), color = cs(WHITE, rgb(160, 240, 225)) },
				{ tex = "vfx_glow", amount = 0.2, life = NR(1.2, 1.8), size = 0.5, grow = 1.5, speed = NR(0.2, 0.5), accel = V(0, 0.4, 0), color = cs(rgb(255, 214, 110)), alpha = 0.6 },
			},
			burst = {
				{ tex = "vfx_star4", amount = 22, life = NR(0.6, 1.1), size = 0.45, speed = NR(5, 9), drag = 4, color = cs(WHITE, rgb(255, 214, 110)) },
				{ tex = "vfx_dust", amount = 10, life = NR(0.5, 0.8), size = 0.5, grow = 1.6, speed = NR(3, 5), drag = 3, at = "feet", color = cs(rgb(255, 246, 226)), alpha = 0.35 },
				{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.6, 0.6), size = 2.2, grow = 4, flat = true, at = "feet", color = cs(rgb(160, 240, 225), rgb(255, 214, 110)), alpha = 0.15 },
			},
		}

		-- Cosmic -------------------------------------------------------------------------------------------------------------

		S.SunbaskIguana = { -- a lazy basking sway with slow tail sweeps and the iguana's proud head-bob now and then, the planets circling over its starry back; trick: a fast head-bob display that flares its little sun
			tier = 11,
			trick = "sun display",
			dur = 2,
			burstAt = 0.55,
			idle = function(h: Data, t: number, a: number): CFrame
				local s = math.sin(t * 0.8)
				local bob = pulse(t, 4, 0.6)
				h.headP += 0.15 * math.abs(math.sin(t * 9)) * bob * a
				h.headY += 0.12 * math.sin(t * 0.5) * a
				h.tailY += 0.3 * math.sin(t * 0.9) * a
				return CFrame.new(0, h.h * 0.01 * bob * a, 0) * CFrame.Angles(0, 0.04 * s * a, 0.02 * s * a)
			end,
			play = function(h: Data, u: number): CFrame
				local up = smooth(seg(u, 0, 0.2)) * (1 - smooth(seg(u, 0.85, 1)))
				h.headP += (0.15 + 0.25 * math.abs(math.sin(u * 40))) * up
				h.tailY += 0.5 * math.sin(u * 20) * up
				return CFrame.new(0, h.h * 0.06 * up, 0) * about(0, h.len * 0.3, 0.15 * up, 0, 0)
			end,
			aura = {
				{ tex = "vfx_nebula", alt = "vfx_glow", amount = 0.3, life = NR(1.8, 2.6), size = 0.6, grow = 1.4, speed = NR(0.1, 0.3), spin = NR(-20, 20), color = cs(rgb(190, 40, 230), rgb(40, 120, 220)), alpha = 0.55 },
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.45, life = NR(1, 1.6), size = 0.26, color = cs(WHITE, rgb(255, 246, 190)) },
				{ tex = "vfx_ember", alt = "vfx_spark", amount = 0.25, life = NR(1, 1.6), size = 0.18, speed = NR(0.2, 0.5), accel = V(0, 0.6, 0), at = "head", color = cs(rgb(255, 220, 120), rgb(255, 170, 50)) },
			},
			burst = {
				{ tex = "vfx_burst_fb", alt = "vfx_glow", book = "once", amount = 1, life = NR(0.5, 0.6), size = 2, grow = 1.5, at = "head", color = cs(rgb(255, 246, 190), rgb(255, 170, 50)), alpha = 0.15 },
				{ tex = "vfx_ember", alt = "vfx_spark", amount = 16, life = NR(0.5, 0.9), size = 0.35, speed = NR(4, 8), drag = 4, at = "head", color = cs(rgb(255, 230, 140), rgb(255, 140, 40)) },
				{ tex = "vfx_nebula", alt = "vfx_glow", amount = 4, life = NR(0.9, 1.3), size = 1.1, grow = 1.6, speed = NR(1, 2), color = cs(rgb(190, 40, 230), rgb(40, 120, 220)), alpha = 0.45 },
			},
		}

		-- Supreme ------------------------------------------------------------------------------------------------------------

		S.RadiantLlama = { -- a proud prancing sway with the long neck gazing about, ear tassels flicking and the crown and halos turning; trick: rears up on its hind legs and spins in a shower of rainbow light
			tier = 12,
			trick = "rainbow prance",
			dur = 2.2,
			burstAt = 0.55,
			idle = function(h: Data, t: number, a: number): CFrame
				local s = math.sin(t * 1.1)
				h.spin += (1.2 * t) % PI2
				h.headY += 0.18 * math.sin(t * 0.5) * a
				h.headP += 0.06 * math.sin(t * 1.1) * a
				h.earR += 0.35 * pulse(t + 0.5, 2.4, 0.18) * a
				h.tailY += 0.3 * math.sin(t * 2.2) * a
				return CFrame.new(0, h.h * 0.008 * math.abs(s) * a, 0) * CFrame.Angles(0, 0, 0.02 * s * a)
			end,
			play = function(h: Data, u: number): CFrame
				local rear = smooth(seg(u, 0, 0.3)) * (1 - smooth(seg(u, 0.8, 1)))
				h.spin += 16 * bell(u)
				h.headP += 0.3 * rear
				h.earR += 0.4 * rear
				h.tailY += 0.5 * math.sin(u * 25) * rear
				return CFrame.new(0, h.h * 0.08 * rear, 0) * about(0, h.len * 0.35, 0.35 * rear, smooth(seg(u, 0.3, 0.75)) * PI2, 0)
			end,
			aura = {
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.55, life = NR(1, 1.6), size = 0.28, color = RAINBOW },
				{ tex = "vfx_glow", amount = 0.2, life = NR(1.2, 1.8), size = 0.5, grow = 1.5, speed = NR(0.2, 0.5), accel = V(0, 0.4, 0), at = "head", color = cs(rgb(255, 206, 90)), alpha = 0.6 },
				{ tex = "vfx_heart", alt = "vfx_glow", amount = 0.2, life = NR(1.6, 2.2), size = 0.26, speed = NR(0.2, 0.4), accel = V(0, 0.4, 0), spin = NR(-20, 20), color = cs(rgb(255, 170, 220), rgb(255, 120, 200)), light = 0.5 },
			},
			burst = {
				{ tex = "vfx_star4", amount = 24, life = NR(0.6, 1.1), size = 0.45, speed = NR(6, 10), drag = 4, color = RAINBOW },
				{ tex = "vfx_shard", alt = "vfx_star4", amount = 14, life = NR(0.6, 1), size = 0.4, speed = NR(4, 8), drag = 4, spin = NR(-200, 200), color = RAINBOW },
				{ tex = "vfx_ring", amount = 1, life = NR(0.7, 0.7), size = 2, grow = 3, flat = true, at = "feet", color = RAINBOW, alpha = 0.2 },
			},
		}

		-- Secret -------------------------------------------------------------------------------------------------------------

		S.SunScarab = { -- a patient push behind the newborn sun, which turns all the time, the beetle swaying and its clubbed antennae twitching; trick: braces, heaves the sun round fast and the dawn flares
			tier = 13,
			trick = "sunrise roll",
			dur = 2.2,
			burstAt = 0.6,
			idle = function(h: Data, t: number, a: number): CFrame
				local s = math.sin(t * 1.6)
				h.spin += (1.0 * t) % PI2
				h.earR += 0.3 * pulse(t + 0.2, 2.2, 0.2) * a
				h.headP += 0.05 * math.sin(t * 1.6) * a
				return CFrame.new(0, 0, -h.len * 0.01 * math.max(0, s) * a) * CFrame.Angles(0.02 * s * a, 0, 0)
			end,
			play = function(h: Data, u: number): CFrame
				local brace = smooth(seg(u, 0, 0.25)) * (1 - smooth(seg(u, 0.8, 1)))
				local heave = arc(seg(u, 0.25, 0.75))
				h.spin += 24 * bell(u)
				h.headP += -0.2 * brace
				h.earR += 0.5 * heave
				return CFrame.new(0, h.h * 0.03 * heave, -h.len * 0.05 * heave) * CFrame.Angles(-0.06 * brace, 0, 0)
			end,
			aura = {
				{ tex = "vfx_ember", alt = "vfx_spark", amount = 0.4, life = NR(1, 1.6), size = 0.2, speed = NR(0.2, 0.5), accel = V(0, 0.8, 0), color = cs(rgb(255, 238, 160), rgb(255, 172, 52)) },
				{ tex = "vfx_glow", amount = 0.25, life = NR(1.2, 1.8), size = 0.7, grow = 1.4, speed = NR(0.1, 0.3), accel = V(0, 0.3, 0), color = cs(rgb(255, 238, 160)), alpha = 0.55 },
				{ tex = "vfx_twinkle_fb", alt = "vfx_star4", book = "loop", amount = 0.4, life = NR(1, 1.6), size = 0.26, color = cs(WHITE, rgb(255, 196, 50)) },
			},
			burst = {
				{ tex = "vfx_burst_fb", alt = "vfx_glow", book = "once", amount = 1, life = NR(0.6, 0.8), size = 2.6, grow = 1.5, color = cs(rgb(255, 250, 200), rgb(255, 172, 52)), alpha = 0.15 },
				{ tex = "vfx_flame_fb", alt = "vfx_glow", book = "loop", amount = 8, life = NR(0.4, 0.7), size = 0.7, grow = 0.6, speed = NR(4, 7), spread = Vector2.new(30, 30), drag = 3, color = cs(rgb(255, 238, 160), rgb(255, 140, 40)), alpha = 0.2 },
				{ tex = "vfx_ember", alt = "vfx_spark", amount = 16, life = NR(0.6, 1), size = 0.35, speed = NR(5, 9), drag = 4, color = cs(rgb(255, 250, 200), rgb(255, 172, 52)) },
				{ tex = "vfx_shock_fb", alt = "vfx_ring", book = "once", amount = 1, life = NR(0.6, 0.6), size = 2.5, grow = 5, flat = true, at = "feet", color = cs(rgb(255, 196, 50)), alpha = 0.15 },
			},
		}
end
