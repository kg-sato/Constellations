--!nocheck
-- WindowScene (owner, 2026-12-22: "make sure no backgrounds are stale solids, always have some creative direction"): the
-- painted world behind a window, always slowly moving, and the sections of the sky behind the cards that belong to them.
-- TierScene's engine draws and moves them: one clock, nothing moves while it is hidden, Reduced Motion shows one still.
--   WindowScene.Mount(frame, name, corner)    Pets, Index, Wings, Workshop or AutoDelete: behind the body of that window
--                                             (ScreenManager), and behind a popup it suits; Solar, Storm or Eclipse: the
--                                             strip of sky behind a sky event's banner; Luck: clouds and clovers over a
--                                             lucky find's own colours; nil for a name it does not know
--   WindowScene.Section(frame, id, corner)    a section of the sky seen from the air: wing cards, the index's places
--   WindowScene.Strip(frame, name, corner, shape)   ToastSky, ToastGreen, ToastGold, ToastRed or a pet's rarity: weather
--                                             blowing through a strip as wide as its words; shape = width / height
--   WindowScene.Veil(frame, color, corner, turn, keys)   the shade between a world and the writing on it
-- Pictures: tools/art/ui_scenes.py (SceneArt) and the tier art (TierArt). tools/art/scene_preview.py draws the worlds
-- without Studio from the block between the marks, so that block stays plain Lua 5.1.
local TierArt = require(script.Parent:WaitForChild("TierArt"))
local SceneArt = require(script.Parent:WaitForChild("SceneArt"))
local TierScene = require(script.Parent:WaitForChild("TierScene"))
local UITheme = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))

local WindowScene = {}

for name, a in SceneArt do
	TierArt[name] = a
end
for n = 1, 12 do -- the sections' paintings (tools/art/zone_art.py)
	local name = string.format("zone_sky_%02d", n)
	TierArt[name] = { name, 0, 0, 1024, 440, 1, 1 }
end

TierArt.clover = { "icon_luck", 0, 0, 256, 256, 1, 1 }

local WORLDS = TierScene.Worlds
local fr, rnd, wave, ends, flash = TierScene.Math.fr, TierScene.Math.rnd, TierScene.Math.wave, TierScene.Math.ends, TierScene.Math.flash
local sin, cos, pi, floor, min = math.sin, math.cos, math.pi, math.floor, math.min
--[[scenes]]
local NONE = { 255, 255, 255, 0 } -- no light behind a pet: there is none
local H = 683 / 1024 -- the paintings' height in their own widths

-- Pets: a pasture in the sky. Islands and clouds sail past at three depths, behind the two trees, whose crowns sway
local function sail(secs, y, bob, from) -- across the sky from the right, rising and sinking a little
	return function(t, i)
		return 1.2 - 1.4 * fr(t / secs + from + i / 2), y + bob * wave(t, 7 + from * 5, from + i * 0.4)
	end
end
WORLDS.WindowPets = { rank = 50, still = 12, lit = NONE,
	cam = function(t)
		return 0.008 * wave(t, 23), 0.006 * wave(t, 17, 0.2), 1.03
	end,
	back = {
		{ cover = "scene_pets", at = 0.75 },
		{ "rays", on = true, w = 1.3, x = 0.98, y = -0.02, a = 0.4, c = { 255, 250, 190 }, move = function(t)
			return nil, nil, t * 2.2
		end },
		{ "isle_shroom", on = true, w = 0.075, c = { 206, 240, 240 }, a = 0.9, n = 2, move = sail(170, 0.32, 0.004, 0.16) },
		{ "isle_cloud", on = true, w = 0.2, a = 0.8, n = 2, move = sail(130, 0.2, 0.003, 0.4) },
		{ "isle_temple", on = true, w = 0.15, n = 1, move = sail(96, 0.235, 0.008, 0.62) },
		{ "isle_cloud", on = true, w = 0.34, n = 2, move = sail(64, 0.36, 0.006, 0.1) },
		{ "isle_tree", on = true, w = 0.19, n = 1, move = sail(74, 0.29, 0.012, 0.28) },
		{ "tree_l", on = true, w = 0.1491, x = 0.0745, y = 0.4722 * H, move = function(t)
			return nil, nil, 0.9 * wave(t, 5.3)
		end },
		{ "tree_r", on = true, w = 0.1224, x = 0.9388, y = 0.5332 * H, move = function(t)
			return nil, nil, 0.9 * wave(t, 4.7, 0.4)
		end },
		{ "petal", on = true, w = 0.024, n = 11, move = function(t, i) -- petals on the wind
			local q = fr(t / (13 + 5 * rnd(i)) + rnd(i + 4))
			return -0.05 + 1.1 * q, 0.1 + 0.45 * rnd(i + 9) + 0.1 * sin(q * 9 + i), 60 * sin(q * 14 + i) + i * 50, nil, 0.6 + 0.8 * rnd(i + 2), floor(t * 8 + i * 3) % 8
		end },
		{ "feather", on = true, w = 0.07, n = 2, move = function(t, i)
			local q = fr(t / 17 + i * 0.5)
			local s = q * 26
			return 0.3 + 0.42 * i + 0.05 * sin(s), -0.06 + 0.8 * q + 0.01 * cos(2 * s), 26 * cos(s), nil, nil, floor(2.5 + 2.4 * sin(s + 0.6))
		end },
	},
}

-- Index: the library above the clouds. Books fly from shelf to shelf, loose pages rise, the lamps flicker, stars blink
local LAMP = { { 0.221, 0.306, 0.17 }, { 0.267, 0.417, 0.12 }, { 0.305, 0.5, 0.08 }, { 0.78, 0.306, 0.17 }, { 0.728, 0.417, 0.12 }, { 0.694, 0.5, 0.08 } }
local STAR = { { 0.383, 0.081 }, { 0.597, 0.161 }, { 0.661, 0.049 }, { 0.399, 0.265 }, { 0.543, 0.297 }, { 0.47, 0.13 } }
local function flier(secs, y, from, back, beat) -- a book: it climbs on each beat of its covers
	return function(t)
		local q = fr(t / secs + from)
		local b = t * beat + from * 7
		local x = 0.08 + 0.84 * q
		return back and 1 - x or x, y - 0.13 * sin(q * pi) - 0.012 * cos(b * 2 * pi), (back and 1 or -1) * (10 * cos(q * pi) + 4), ends(q, 0.1), nil, floor(b * 2) % 2
	end
end
WORLDS.WindowIndex = { rank = 50, still = 5, lit = NONE,
	cam = function(t)
		return 0.007 * wave(t, 21), 0.005 * wave(t, 15, 0.3), 1.035 + 0.012 * wave(t, 27)
	end,
	back = {
		{ cover = "scene_index", at = 0.5 },
		{ "glint", on = true, w = 0.035, n = 6, move = function(t, i)
			local b = 0.5 + 0.5 * wave(t, 2.6 + rnd(i), i * 0.37)
			return STAR[i + 1][1], STAR[i + 1][2], nil, b * b
		end },
		{ "shoot", on = true, w = 0.24, c = { 210, 220, 255 }, move = function(t)
			local q = fr(t / 7) * 7
			local s = floor(t / 7)
			return 0.62 - 0.3 * q + 0.1 * rnd(s), 0.08 + 0.13 * q + 0.06 * rnd(s + 3), 156, q < 1 and sin(q * pi) or 0
		end },
		{ "cloud_near", on = true, w = 0.5, c = { 128, 112, 236 }, a = 0.55, n = 2, move = function(t, i)
			return 0.12 + 0.76 * fr(t / 60 + i / 2), 0.5, nil, ends(fr(t / 60 + i / 2), 0.2)
		end },
		{ "book", on = true, w = 0.075, c = { 170, 160, 230 }, move = flier(15, 0.3, 0.1, true, 1.5) },
		{ "page1", on = true, w = 0.035, c = { 226, 214, 240 }, n = 3, move = function(t, i)
			local q = fr(t / 12 + i / 3)
			return 0.36 + 0.14 * i + 0.03 * sin(q * 12 + i), 0.56 - 0.5 * q, q * 300 + i * 90, ends(q, 0.18), 1 - 0.3 * q
		end },
		{ "glow", on = true, w = 1, c = { 255, 190, 96 }, n = 6, move = function(t, i) -- each lamp breathes and gutters
			local l = LAMP[i + 1]
			return l[1], l[2] * H, nil, 0.6 + 0.1 * wave(t, 1.7, i * 0.3) + 0.06 * wave(t, 0.37, i * 0.7), l[3] * 1.15
		end },
		{ "book", on = true, w = 0.13, move = flier(11, 0.33, 0.55, false, 1.25) },
		{ "book_side", on = true, w = 0.09, move = function(t)
			local q = fr(t / 14 + 0.3)
			return 0.98 - 0.96 * q, 0.2 + 0.09 * sin(q * 7) + 0.008 * sin(t * 8), 9 * sin(t * 8) - 8, ends(q, 0.08)
		end },
		{ "page0", on = true, w = 0.055, n = 3, move = function(t, i)
			local q = fr(t / 9 + i / 3 + 0.1)
			return 0.1 + 0.4 * i + 0.04 * sin(q * 10 + i * 2), 0.66 - 0.66 * q, -q * 260 + i * 120, ends(q, 0.15)
		end },
		{ "scroll", on = true, w = 0.075, move = function(t)
			return 0.86 + 0.02 * wave(t, 9), 0.5 + 0.02 * wave(t, 5.5), 8 * wave(t, 7)
		end },
		{ "glow", on = true, w = 0.02, c = { 255, 224, 150 }, n = 9, move = function(t, i) -- golden dust
			local q = fr(t / (9 + 5 * rnd(i)) + rnd(i + 3))
			return 0.06 + 0.88 * rnd(i + 11) + 0.02 * sin(q * 9 + i), 0.62 - 0.55 * q, nil, ends(q, 0.25), 0.6 + 0.9 * rnd(i + 6)
		end },
	},
}

-- Wings: flying at full speed over the clouds. Everything streams out of the point the sun stands on
local VX, VY = 0.5, 0.28
local function past(secs, turn, size, k0) -- out from the sun along its own line, faster and larger the nearer it comes
	return function(t, i)
		local q = fr(t / secs + rnd(i * 3 + 1))
		local a = turn(i, floor(t / secs + rnd(i * 3 + 1)))
		local r = 0.02 + 0.8 * q * q * q
		return VX + r * cos(a), VY + r * sin(a), nil, ends(q, 0.14), size * (k0 + 1.6 * q * q * q)
	end
end
local function below(i, s) -- a direction under the horizon, left and right in turn, never straight at the middle
	local a = 0.16 + 0.75 * rnd(i + s * 7)
	return i % 2 == 0 and a or pi - a
end
WORLDS.WindowWings = { rank = 50, still = 3, lit = NONE,
	cam = function(t) -- the bumps of a fast flight
		return 0.006 * wave(t, 3.1) + 0.004 * wave(t, 1.3), 0.006 * wave(t, 2.3) + 0.003 * wave(t, 0.9), 1.035
	end,
	back = {
		{ cover = "scene_road", at = 0.45 },
		{ "rays", on = true, w = 1.1, x = VX, y = VY, a = 0.5, c = { 255, 244, 190 }, move = function(t)
			return nil, nil, t * 5
		end },
		{ "glow", on = true, w = 0.5, x = VX, y = VY, c = { 255, 240, 176 }, move = function(t)
			return nil, nil, nil, 0.75 + 0.15 * wave(t, 2.7), 1 + 0.06 * wave(t, 2.7)
		end },
		{ "shoot", on = true, w = 0.3, a = 0.7, n = 9, move = function(t, i) -- wind
			local p = 1.2 + 0.5 * rnd(i)
			local q, s = fr(t / p + rnd(i + 2)), floor(t / p + rnd(i + 2))
			local a = 2 * pi * rnd(i * 5 + s)
			local r = 0.06 + 0.75 * q * q
			return VX + r * cos(a), VY + r * sin(a), a * 180 / pi, ends(q, 0.2), 0.3 + 1.1 * q * q
		end },
		{ "cloud_near", on = true, w = 0.4, n = 6, move = past(4.2, below, 1, 0.06) },
		{ "cloud_near", on = true, w = 0.75, a = 0.9, n = 3, move = past(2.9, below, 1, 0.05) },
		{ "feather", on = true, w = 0.12, n = 3, move = function(t, i)
			local x, y, _, a, k = past(3.4, function(j, s)
				return 2 * pi * rnd(j * 9 + s)
			end, 1, 0.1)(t, i + 20)
			return x, y, t * 200 + i * 90, a * min(1, 3 * k - 0.5), k, floor(t * 12 + i) % 8
		end },
	},
}

-- Workshop: the wing maker's forge. Two wheels turn into each other under the arch, embers and feathers of heat rise
local HOT = { 0.5, 0.607 }
local GX, GY, GW, GD = 0.375, 0.115, 0.23, 212 -- the large wheel, and where from it the small one stands (degrees)
local SW = GW * 250 / 290 -- both have teeth of one size, 12 and 10 of them
local REACH = (145 + 125 - 26) / 290 * GW -- from middle to middle with the teeth in each other
WORLDS.WindowWorkshop = { rank = 50, still = 2, lit = NONE,
	cam = function(t)
		return 0.006 * wave(t, 19), 0.005 * wave(t, 14, 0.2), 1.03
	end,
	back = {
		{ cover = "scene_forge", at = 0.8 },
		{ "gear1", on = true, w = GW * 1.5, x = 0.665, y = 0.1, c = { 92, 48, 58 }, move = function(t) -- a great one far back in the dark
			return nil, nil, -t * 5
		end },
		{ "gear1", on = true, w = SW, c = { 206, 158, 120 }, x = GX - REACH * cos(GD * pi / 180), y = GY - REACH * sin(GD * pi / 180), move = function(t)
			return nil, nil, -1.2 * t * 16 + 2.2 * (GD - 180)
		end },
		{ "gear0", on = true, w = GW, x = GX, y = GY, c = { 214, 160, 130 }, move = function(t)
			return nil, nil, t * 16
		end },
		{ "puff_storm", on = true, w = 0.5, c = { 255, 130, 90 }, a = 0.4, n = 3, move = function(t, i) -- smoke, lit from below
			local q = fr(t / 10 + i / 3)
			return HOT[1] + 0.09 * sin(q * 5 + i * 2), HOT[2] - 0.05 - 0.5 * q, 14 * sin(q * 4 + i), ends(q, 0.3), 0.7 + 0.9 * q
		end },
		{ "glow", on = true, w = 1.05, c = { 255, 132, 40 }, move = function(t)
			return HOT[1], HOT[2], nil, 0.62 + 0.1 * wave(t, 2.1) + 0.06 * wave(t, 0.43), 1 + 0.04 * wave(t, 2.1)
		end },
		{ "hot_feather", on = true, w = 0.032, n = 3, move = function(t, i) -- new feathers leave the fire
			local q = fr(t / 8 + i / 3)
			return HOT[1] + (i - 1) * 0.15 + 0.035 * sin(q * 8 + i), HOT[2] - 0.02 - 0.55 * q, 28 * cos(q * 8 + i), ends(q, 0.16)
		end },
		{ "ember", on = true, w = 0.018, n = 16, move = function(t, i)
			local p = 3 + 2.5 * rnd(i)
			local q = fr(t / p + rnd(i + 5))
			return HOT[1] + 0.34 * (rnd(i + 8) - 0.5) + (0.03 + 0.05 * q) * sin(q * 9 + i * 2), HOT[2] - 0.02 - 0.62 * q, nil, ends(q, 0.2), (0.5 + 0.9 * rnd(i + 1)) * (1 - 0.5 * q)
		end },
	},
}

-- Auto Delete: the eye of a whirlwind, which draws loose feathers in
local function drawn(secs, k) -- round and round into the eye, quicker and smaller the nearer it is
	return function(t, i)
		local q = fr(t / secs + rnd(i * 2 + 1))
		local r = 0.72 * (1 - q) ^ 1.2
		local a = i * 2.4 - 9 * q / (0.35 + r)
		return r * cos(a), r * sin(a), a * 180 / pi + 90 + t * 60, ends(q, 0.12), k * (0.25 + 1.1 * r), floor(t * 12 + i * 3) % 8
	end
end
WORLDS.WindowAutoDelete = { rank = 50, still = 3, lit = NONE,
	back = {
		{ cover = "scene_eye", spin = true, move = function(t)
			return nil, nil, -t * 3
		end },
		{ "glow", w = 0.6, c = { 255, 190, 250 }, move = function(t)
			return nil, nil, nil, 0.7 + 0.2 * wave(t, 6), 1 + 0.12 * wave(t, 6)
		end },
		{ "feather", w = 0.12, c = { 255, 168, 232 }, n = 6, move = drawn(15, 1) },
		{ "feather", w = 0.18, c = { 214, 232, 255 }, n = 5, move = drawn(18, 1) },
	},
}

-- the twelve sections: the camera glides along the painting, with what blows there
local function rising(art, w, c, n, secs)
	return { art, w = w, c = c, n = n, move = function(t, i)
		local q = fr(t / (secs * (0.8 + 0.5 * rnd(i))) + rnd(i + 3))
		return -0.46 + 0.92 * rnd(i + 7) + 0.03 * sin(q * 9 + i), 0.75 - 1.5 * q, nil, ends(q, 0.15), 0.6 + 0.8 * rnd(i + 1)
	end }
end
local function falling(art, w, c, n, secs, spin)
	return { art, w = w, c = c, n = n, move = function(t, i)
		local q = fr(t / (secs * (0.8 + 0.5 * rnd(i))) + rnd(i + 3))
		local s = q * 14 + i
		return -0.46 + 0.92 * rnd(i + 7) + 0.07 * sin(s), -0.75 + 1.5 * q, spin and t * spin + i * 70 or 26 * cos(s), ends(q, 0.1), 0.7 + 0.5 * rnd(i + 1), floor(2.5 + 2.4 * sin(s + 0.6))
	end }
end
local function twinkling(art, w, c, n)
	return { art, w = w, c = c, n = n, move = function(t, i)
		local p = 2.2 + 1.4 * rnd(i)
		local q, s = fr(t / p + rnd(i + 2)), floor(t / p + rnd(i + 2))
		return -0.46 + 0.92 * rnd(i * 3 + s), -0.6 + 1.2 * rnd(i * 5 + s + 1), t * 20, sin(q * pi) ^ 2, 0.5 + 0.8 * rnd(i + s)
	end }
end
local function shooting(c, secs)
	return { "shoot", w = 0.55, c = c, n = 2, move = function(t, i)
		local q, s = fr(t / secs + i / 2) * secs, floor(t / secs + i / 2)
		return 0.7 - 1.5 * q, -0.6 + 0.6 * rnd(s + i) + 0.6 * q, 158, q < 1 and sin(q * pi) or 0
	end }
end
local function sailing(art, w, c, y, secs, a)
	return { art, w = w, c = c, a = a, n = 2, move = function(t, i)
		return 1.1 - 2.2 * fr(t / secs + i / 2), y + 0.03 * wave(t, 6, i / 2)
	end }
end
local AIR = {
	{ sailing("cloud_mid", 0.7, nil, 0.34, 26, 0.95), falling("feather", 0.17, nil, 3, 9) },
	{ sailing("cloud_mid", 0.75, { 255, 214, 240 }, 0.36, 24, 0.95), twinkling("glint", 0.16, { 255, 240, 170 }, 6) },
	{ { "bolt0", w = 0.34, x = -0.3, y = -0.2, move = function(t)
		return nil, nil, nil, flash(t, 9, 0.03)
	end }, sailing("puff_storm", 0.8, { 190, 190, 255 }, 0.36, 24, 0.9), rising("glint", 0.09, { 140, 240, 255 }, 5, 8) },
	{ shooting({ 200, 236, 255 }, 9), twinkling("glint", 0.13, nil, 7) },
	{ twinkling("glint", 0.12, { 207, 230, 255 }, 7), rising("glow", 0.07, { 214, 228, 255 }, 6, 10) },
	{ twinkling("glint", 0.15, { 255, 214, 120 }, 7), rising("glow", 0.1, { 255, 150, 240 }, 5, 9) },
	{ rising("ember", 0.06, nil, 11, 8) },
	{ falling("glint", 0.09, { 214, 244, 255 }, 9, 9, 40) },
	{ rising("glow", 0.09, { 140, 255, 176 }, 9, 6), twinkling("glint", 0.11, { 150, 255, 200 }, 4) },
	{ { "glint", w = 0.12, c = { 201, 166, 255 }, n = 8, move = function(t, i) -- drawn round the hole
		local q = fr(t / 6 + i / 8)
		local a, r = i * 2.1 + 7 * q, 0.62 * (1 - q)
		return r * cos(a), -0.05 + r * sin(a) * 0.8, t * 60, ends(q, 0.15), 0.4 + r
	end } },
	{ sailing("cloud_mid", 0.75, { 255, 238, 206 }, 0.36, 26, 0.95), falling("feather", 0.17, { 255, 236, 180 }, 4, 9) },
	{ twinkling("glint", 0.16, { 255, 224, 192 }, 8), shooting({ 255, 236, 214 }, 9) },
}
for n = 1, 12 do
	local back = { { pan = string.format("zone_sky_%02d", n), move = function(t)
		return 0.5 + 0.42 * wave(t, 38, n * 0.17)
	end } }
	for _, l in ipairs(AIR[n]) do
		back[#back + 1] = l
	end
	WORLDS["Section" .. n] = { rank = 40, still = 2, lit = NONE, back = back }
end

-- Solar, Storm, Eclipse: the banner of a sky event (LuckBanner), four times as wide as high. The sun, the bolt or the
-- eclipse itself stands at its left end (SUNX), and what it does to the sky runs along the strip
local SUNX = -0.5225
local function race(art, w, y, secs, c, r) -- a bank of clouds along the strip's edge
	return { art, w = w, c = c, r = r, n = 3, move = function(t, i)
		return w * (1.5 - 3 * fr(t / secs + i / 3)), y
	end }
end
local function strike(art, at) -- a bolt somewhere along the strip, each time in another place
	return { art, w = 0.17, move = function(t)
		return -0.28 + 0.86 * rnd(floor(t / 1.9 - at) + 7 * at), 0, nil, flash(t, 1.9, at)
	end }
end
WORLDS.WindowSolar = { rank = 45, still = 2, lit = NONE,
	back = {
		{ cover = "sky_eternal", at = 0.7, c = { 255, 196, 150 } },
		{ "glow", w = 1.7, x = SUNX, y = 0, a = 0.9, c = { 255, 150, 40 } },
		{ "rays", w = 2.3, x = SUNX, y = 0, c = { 255, 226, 130 }, move = function(t)
			return nil, nil, t * 9
		end },
		{ "rays", w = 1.6, x = SUNX, y = 0, a = 0.8, c = { 255, 170, 60 }, move = function(t)
			return nil, nil, -t * 14
		end },
		{ "fireroad", w = 1.1, n = 3, a = 0.95, move = function(t, i) -- the land's edge burns
			return 1.65 - 3.3 * fr(t / 7 + i / 3), 0.115 + 0.012 * wave(t, 0.9, i * 0.4)
		end },
		{ "glow", w = 0.7, x = SUNX, y = 0, c = { 255, 226, 130 }, move = function(t)
			return nil, nil, nil, 0.75 + 0.25 * wave(t, 1.6), 1 + 0.1 * wave(t, 1.6)
		end },
		{ "ember", w = 0.05, n = 16, move = function(t, i) -- sparks blown out of the sun, along the strip
			local q = fr(t / (2.4 + 1.8 * rnd(i)) + rnd(i + 1))
			return SUNX + 0.12 + 1.12 * q, (rnd(i + 4) - 0.5) * (0.12 + 0.26 * q) + 0.02 * sin(q * 9 + i), nil, ends(q, 0.15), (0.5 + 0.9 * rnd(i + 8)) * (1 - 0.4 * q)
		end },
	},
}
WORLDS.WindowStorm = { rank = 45, still = 0.2, lit = NONE,
	back = {
		{ cover = "sky_epic", at = 0.3 },
		{ "glow", w = 1.5, c = { 160, 210, 255 }, move = function(t)
			return -0.2 + 0.7 * rnd(floor(t / 1.9) + 1), -0.06, nil, 0.85 * math.max(flash(t, 1.9, 0.05), flash(t, 1.9, 0.55))
		end },
		race("bank_storm", 0.86, -0.125, 12, { 150, 150, 230 }, 180),
		strike("bolt0", 0.05),
		strike("bolt3", 0.55),
		{ tile = "rain", p = 0.3, a = 0.8, move = function(t)
			return -t / 0.95, t / 0.26
		end },
		race("bank_storm", 0.72, 0.135, 6),
	},
}
WORLDS.WindowEclipse = { rank = 45, still = 2, lit = NONE,
	back = {
		{ cover = "sky_cosmic", at = 0.3 },
		{ "aurora1", w = 1.3, n = 2, a = 0.75, c = { 255, 170, 250 }, move = function(t, i)
			return 1.3 - 2.6 * fr(t / 26 + i / 2), -0.03 + 0.02 * wave(t, 5, i / 2)
		end },
		{ "rays", w = 1.9, x = SUNX, y = 0, c = { 255, 130, 230 }, move = function(t)
			return nil, nil, t * 6
		end },
		{ "glow", w = 0.62, x = SUNX, y = 0, c = { 255, 90, 210 }, move = function(t)
			return nil, nil, nil, 0.6 + 0.2 * wave(t, 2.4), 1 + 0.08 * wave(t, 2.4)
		end },
		{ "glint", w = 0.075, c = { 255, 214, 250 }, n = 12, move = function(t, i)
			local b = 0.5 + 0.5 * wave(t, 1.6 + rnd(i), i * 0.37)
			return -0.36 + 0.96 * rnd(i + 3), 0.27 * (rnd(i + 8) - 0.5), nil, b * b, 0.6 + 0.6 * rnd(i + 5)
		end },
		race("bank_night", 0.8, 0.135, 14, { 190, 130, 255 }),
	},
}

-- Toasts: a notice is a strip as wide as its words, so its things are measured by its height (3.2 heights to the unit,
-- WindowScene.Strip) and go on past both ends of the longest one
local function bank(art, w, y, secs, c, a, r)
	return { art, w = w, c = c, a = a, r = r, n = 6, move = function(t, i)
		return w * (3 - 6 * fr(t / secs + i / 6)), y
	end }
end
local function blown(art, w, n, c, secs, spin) -- carried along the strip, each thing at its own pace and height
	return { art, w = w, c = c, n = n, move = function(t, i)
		local q = fr(t / (secs * (0.7 + 0.6 * rnd(i + 2))) + rnd(i))
		return 2.4 - 4.8 * q, 0.2 * (rnd(i + 5) - 0.5) + 0.03 * wave(t, 1.7, rnd(i + 9)), t * spin * (0.6 + rnd(i + 4)) + 360 * rnd(i + 1), nil, 0.7 + 0.6 * rnd(i + 7)
	end }
end
local function lights(w, n, c)
	return { "glint", w = w, c = c, n = n, move = function(t, i)
		local b = 0.5 + 0.5 * wave(t, 1.4 + rnd(i), i * 0.37)
		return 4.6 * (rnd(i + 3) - 0.5), 0.24 * (rnd(i + 8) - 0.5), nil, b * b, 0.6 + 0.7 * rnd(i + 5)
	end }
end
WORLDS.WindowLuck = { rank = 45, still = 2, lit = NONE, -- no sky of its own: the banner's colours run under it
	back = {
		{ "rays", w = 2.6, x = -0.52, a = 0.6, move = function(t) -- out of the big clover at its left end
			return nil, nil, t * 9
		end },
		bank("cloud_mid", 0.62, -0.09, 50, nil, 0.4),
		bank("cloud_mid", 0.95, 0.15, 20, nil, 0.9),
		blown("clover", 0.11, 8, nil, 7, 70),
		lights(0.13, 14, { 255, 255, 225 }),
	},
}
WORLDS.ToastSky = { rank = 45, still = 2, lit = NONE,
	back = {
		{ cover = "sky_rare", at = 0.62 },
		bank("cloud_mid", 0.62, -0.07, 60, { 190, 224, 255 }, 0.7),
		bank("cloud_mid", 0.86, 0.135, 26, { 214, 236, 255 }),
		blown("feather", 0.13, 5, nil, 9, 40),
	},
}
WORLDS.ToastGreen = { rank = 45, still = 2, lit = NONE,
	back = {
		{ cover = "sky_uncommon", at = 0.35 },
		bank("cloud_mid", 0.8, 0.12, 30, { 190, 255, 150 }, 0.75),
		blown("leaf0", 0.1, 8, nil, 6, 90),
		lights(0.13, 14, { 244, 255, 170 }),
	},
}
WORLDS.ToastGold = { rank = 45, still = 2, lit = NONE,
	back = {
		{ cover = "sky_legendary", at = 0.55 },
		{ "rays", w = 1.9, y = 0.1, a = 0.7, c = { 255, 236, 150 }, move = function(t)
			return nil, nil, t * 12
		end },
		bank("bank_gold", 1, 0.115, 24),
		lights(0.14, 16, { 255, 250, 205 }),
	},
}
WORLDS.ToastRed = { rank = 45, still = 0.2, lit = NONE,
	back = {
		{ cover = "sky_mythic", at = 0.7 },
		{ "glow", w = 1.2, c = { 255, 120, 90 }, move = function(t)
			return 3.2 * (rnd(floor(t / 1.3)) - 0.5), -0.05, nil, 0.8 * flash(t, 1.3, 0.05)
		end },
		bank("bank_storm", 0.86, -0.115, 22, { 255, 120, 140 }, 1, 180),
		{ "bolt0", w = 0.17, c = { 255, 214, 170 }, move = function(t)
			return 3.2 * (rnd(floor(t / 1.3)) - 0.5), 0, nil, flash(t, 1.3, 0.05)
		end },
		bank("bank_storm", 0.72, 0.125, 11, { 255, 90, 110 }),
	},
}
--[[/scenes]]

-- the colours of each world's picture (top, middle, foot), measured: what shows until the picture itself is there
local BASE = {
	Pets = { "#67E0E7", "#A4E4C4", "#91D76B" }, Index = { "#221E89", "#3C3BAE", "#373D98" }, Wings = { "#60BEF1", "#D3E0E7", "#B3D1F3" },
	Workshop = { "#4F1810", "#681F19", "#A74013" }, AutoDelete = { "#6D26BB", "#7528C0", "#5C20BC" },
	Solar = { "#CA5029", "#DC7435", "#EC7B20" }, Storm = { "#352378", "#403472", "#5C3A99" }, Eclipse = { "#782D91", "#7B42AD", "#3B29A2" },
}

function WindowScene.Mount(frame, name, corner)
	if WORLDS["Window" .. name] then
		local base = BASE[name]
		if base then
			local b = UITheme.frame(frame, { Name = "SceneBase", Color = Color3.new(1, 1, 1), ZIndex = 0 })
			b:SetAttribute("Decor", true)
			UITheme.corner(b, corner or 0.04)
			local g = Instance.new("UIGradient")
			g.Rotation = 90
			g.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.fromHex(base[1])), ColorSequenceKeypoint.new(0.5, Color3.fromHex(base[2])), ColorSequenceKeypoint.new(1, Color3.fromHex(base[3])) })
			g.Parent = b
		end
		return TierScene.Mount(frame, "Window" .. name, { Group = true, Corner = corner or 0.04, Level = 3, Focus = Vector2.new(0.5, 0.5), ZIndex = 0 })
	end
	return nil
end

function WindowScene.Section(frame, id, corner)
	-- a group since 2026-12-22: a cloud at the foot was cut square there and showed outside the card's round corners
	return TierScene.Mount(frame, "Section" .. id, { Group = true, First = false, Corner = corner, Level = 3, Focus = Vector2.new(0.5, 0.5), ZIndex = 0 })
end

function WindowScene.Strip(frame, name, corner, shape)
	return TierScene.Mount(frame, name, { Group = true, Corner = corner, Level = 3, Focus = Vector2.new(0.5, 0.5), ZIndex = 0, Scale = 3.2 / math.max(1, shape * 0.8) })
end

function WindowScene.Veil(frame, color, corner, turn, keys) -- keys: { place, transparency, ... } along the turn (degrees); color may be a pair, first to last
	local pair = type(color) == "table"
	local v = UITheme.frame(frame, { Name = "Veil", Color = if pair then Color3.new(1, 1, 1) else color, ZIndex = 1 })
	v:SetAttribute("Decor", true)
	UITheme.corner(v, corner)
	local g, q = Instance.new("UIGradient"), {}
	for i = 1, #keys, 2 do
		table.insert(q, NumberSequenceKeypoint.new(keys[i], keys[i + 1]))
	end
	if pair then
		g.Color = ColorSequence.new(color[1], color[2])
	end
	g.Rotation, g.Transparency = turn, NumberSequence.new(q)
	g.Parent = v
	return v
end

-- the pictures are there before a window first opens: fetched one by one once the first screen has settled. A picture that
-- was only fetched still came 0.3 to 0.9 s after its window, so they stay in memory: a label each, a dot that is all but
-- clear
task.delay(8, function()
	local keep = Instance.new("ScreenGui")
	keep.Name, keep.ResetOnSpawn = "SceneKeep", false
	keep.Parent = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
	for _, name in { "tier_sky", "tier_breeze", "scene_pets", "scene_index", "scene_road", "scene_bits", "fig_shop", "ray_soft", "pat_coin", "pat_note", "pat_clover", "pat_star", "pat_paw", "pat_tune", "load_near", "scene_forge", "scene_eye", "load_mid", "tier_cloud", "ui_cloud_a", "ui_cloud_b" } do
		local im = Instance.new("ImageLabel") -- asked with the label itself, as UITheme does: an id alone answers Failure
		im.Image = UITheme.image(name) or ""
		pcall(function()
			game:GetService("ContentProvider"):PreloadAsync({ im })
		end)
		im.AnchorPoint, im.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.001, 0.001)
		im.Size, im.ImageTransparency, im.BackgroundTransparency, im.Parent = UDim2.fromScale(0.002, 0.002), 0.98, 1, keep
	end
end)

return WindowScene
