--!nocheck
-- WindowScene (owner, 2026-12-22: "make sure no backgrounds are stale solids, always have some creative direction"): the
-- painted world behind a window, always slowly moving, and the sections of the sky behind the cards that belong to them.
-- TierScene's engine draws and moves them: one clock, nothing moves while it is hidden, Reduced Motion shows one still.
--   WindowScene.Mount(frame, name, corner)    Pets, Index, Wings or AutoDelete: behind the body of that window
--                                             (ScreenManager), and behind a popup it suits; Workshop: windmills,
--                                             behind an upgrade's card; Solar, Storm or Eclipse: the
--                                             strip of sky behind a sky event's banner (Frost: Boreas', and the
--                                             Frostfall window's too); Luck: clouds and clovers over a
--                                             lucky find's own colours; Ship and ShipSea: the airship's card;
--                                             nil for a name it does not know
--   WindowScene.Section(frame, id, corner, view)   a section of the sky seen from the air: wing cards, the index's places, the
--                                             arrival card, the launch card (view "Low")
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

local PLACE = {} -- a cut-out piece: its middle, width and height in the painting
for name, a in SceneArt do
	TierArt[name] = a
	PLACE[name] = { a[8], a[9], a[10], a[10] and a[10] * a[5] / a[4] }
end

TierArt.ship_bank = { "ui_cloud_bank", 0, 0, 1024, 256, 1, 1 }
TierArt.clover = { "icon_luck", 0, 0, 256, 256, 1, 1 }

local WORLDS = TierScene.Worlds
local fr, rnd, wave, ends, flash = TierScene.Math.fr, TierScene.Math.rnd, TierScene.Math.wave, TierScene.Math.ends, TierScene.Math.flash
local sin, cos, pi, floor, min = math.sin, math.cos, math.pi, math.floor, math.min
--[[scenes]]
local NONE = { 255, 255, 255, 0 } -- no light behind a pet: there is none
local H = 683 / 1024 -- the paintings' height in their own widths

-- Pets: a pasture in the sky. Islands and clouds sail past at three depths, behind the two trees, which sway. Built of blocks since
-- 2026-12-23 (owner, of the covers' clouds: "is there a way to implement a similar look?"; zone_scenes.py, ui_scenes.py pasture)
local function sail(secs, y, bob, from) -- across the sky from the right, rising and sinking a little
	return function(t, i)
		return 1.2 - 1.4 * fr(t / secs + from + i / 2), y + bob * wave(t, 7 + from * 5, from + i * 0.4)
	end
end
local function tree(name, side, secs, from) -- it stands at the picture's edge (side 0 left, 1 right) and sways about its foot
	local q, k = PLACE[name], 0.8
	return { name, on = true, w = k * q[3], x = side + k * (q[1] - side), y = q[2] + q[4] / 2, pv = { 0, -k * q[4] / 2 }, move = function(t)
		return nil, nil, 0.6 * wave(t, secs, from)
	end }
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
		{ "pets_wild", on = true, w = 0.06, c = { 206, 240, 246 }, n = 2, move = sail(170, 0.3, 0.004, 0.16) },
		{ "pets_puff", on = true, w = 0.13, n = 2, move = sail(130, 0.17, 0.003, 0.4) },
		{ "pets_home", on = true, w = 0.12, n = 1, move = sail(96, 0.235, 0.008, 0.62) },
		{ "pets_puff", on = true, w = 0.24, n = 2, move = sail(64, 0.34, 0.006, 0.1) },
		{ "pets_wild", on = true, w = 0.15, n = 1, move = sail(74, 0.27, 0.012, 0.28) },
		tree("pets_treel", 0, 5.3, 0),
		tree("pets_treer", 1, 4.7, 0.4),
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

-- Index: the library above the clouds, of blocks like the pasture. Books fly from shelf to shelf, loose pages rise, the lamps flicker,
-- stars blink. LAMP: as zone_scenes.py prints it
local LAMP = { { 0.2192, 0.2629, 0.126 }, { 0.2692, 0.2869, 0.096 }, { 0.3073, 0.3044, 0.082 }, { 0.7808, 0.2629, 0.126 }, { 0.7308, 0.2869, 0.096 }, { 0.6927, 0.3044, 0.082 } }
local STAR = { { 0.383, 0.1 }, { 0.597, 0.161 }, { 0.62, 0.105 }, { 0.399, 0.225 }, { 0.543, 0.21 }, { 0.47, 0.075 } }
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
		{ "index_puff", on = true, w = 0.12, a = 0.9, n = 2, move = function(t, i) -- between the farthest pillars
			local q = fr(t / 60 + i / 2)
			return 0.385 + 0.23 * q, 0.235 + 0.05 * i, nil, ends(q, 0.2)
		end },
		{ "index_book", on = true, w = 0.07, c = { 190, 180, 236 }, move = flier(15, 0.3, 0.1, true, 1.5) },
		{ "index_page", on = true, w = 0.032, c = { 226, 214, 240 }, n = 3, move = function(t, i)
			local q = fr(t / 12 + i / 3)
			return 0.36 + 0.14 * i + 0.03 * sin(q * 12 + i), 0.56 - 0.5 * q, q * 300 + i * 90, ends(q, 0.18), 1 - 0.3 * q
		end },
		{ "glow", on = true, w = 1, c = { 255, 190, 96 }, n = 6, move = function(t, i) -- each lamp breathes and gutters
			local l = LAMP[i + 1]
			return l[1], l[2], nil, 0.42 + 0.1 * wave(t, 1.7, i * 0.3) + 0.06 * wave(t, 0.37, i * 0.7), l[3] * 1.5
		end },
		{ "index_book", on = true, w = 0.12, move = flier(11, 0.33, 0.55, false, 1.25) },
		{ "index_side", on = true, w = 0.07, move = function(t)
			local q = fr(t / 14 + 0.3)
			return 0.98 - 0.96 * q, 0.2 + 0.09 * sin(q * 7) + 0.008 * sin(t * 8), 9 * sin(t * 8) - 8, ends(q, 0.08)
		end },
		{ "index_page", on = true, w = 0.05, n = 3, move = function(t, i)
			local q = fr(t / 9 + i / 3 + 0.1)
			return 0.1 + 0.4 * i + 0.04 * sin(q * 10 + i * 2), 0.66 - 0.66 * q, -q * 260 + i * 120, ends(q, 0.15)
		end },
		{ "index_scroll", on = true, w = 0.085, move = function(t)
			return 0.86 + 0.02 * wave(t, 9), 0.5 + 0.02 * wave(t, 5.5), 8 * wave(t, 7)
		end },
		{ "glow", on = true, w = 0.02, c = { 255, 224, 150 }, n = 9, move = function(t, i) -- golden dust
			local q = fr(t / (9 + 5 * rnd(i)) + rnd(i + 3))
			return 0.06 + 0.88 * rnd(i + 11) + 0.02 * sin(q * 9 + i), 0.62 - 0.55 * q, nil, ends(q, 0.25), 0.6 + 0.9 * rnd(i + 6)
		end },
	},
}

-- Wings: flying at full speed over the clouds, of blocks like the pasture. Everything streams out of the point the sun stands on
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
		{ "road_puff", on = true, w = 0.24, n = 6, move = past(4.2, below, 1, 0.06) },
		{ "road_puff", on = true, w = 0.44, n = 3, move = past(2.9, below, 1, 0.05) },
		{ "feather", on = true, w = 0.12, n = 3, move = function(t, i)
			local x, y, _, a, k = past(3.4, function(j, s)
				return 2 * pi * rnd(j * 9 + s)
			end, 1, 0.1)(t, i + 20)
			return x, y, t * 200 + i * 90, a * min(1, 3 * k - 0.5), k, floor(t * 12 + i) % 8
		end },
	},
}

-- Workshop: windmills on the clouds in a bright wind (owner, 2026-12-25: "Change the coloring for the red / magma looking upgrade UI"), of
-- blocks like the pasture and quiet like the Shop. MILL: the middle of each one's sails and their size, as zone_scenes.py prints them
local MILL = { { 0.2724, 0.2647, 0.447 }, { 0.7126, 0.2926, 0.32 }, { 0.5664, 0.3552, 0.167 } }
local function mill(i, turn)
	local m = MILL[i]
	return { "wind_sails", on = true, w = m[3] * PLACE.wind_sails[3], x = m[1], y = m[2], move = function(t)
		return nil, nil, t * turn + i * 25
	end }
end
WORLDS.WindowWorkshop = { rank = 50, still = 2, lit = NONE,
	cam = function(t)
		return 0.006 * wave(t, 21), 0.004 * wave(t, 16, 0.2), 1.03
	end,
	back = {
		{ cover = "scene_wind", at = 0.4 },
		{ "glow", on = true, w = 0.62, x = 0.09, y = 0.06, c = { 255, 250, 232 }, move = function(t)
			return nil, nil, nil, 0.6 + 0.06 * wave(t, 6)
		end },
		{ "road_puff", on = true, w = 0.12, n = 2, move = sail(110, 0.16, 0.003, 0.3) },
		mill(3, 26),
		mill(2, 22),
		mill(1, 18),
		{ "road_puff", on = true, w = 0.2, n = 1, move = sail(70, 0.13, 0.006, 0.75) },
		{ "shoot", on = true, w = 0.26, a = 0.4, n = 3, move = function(t, i) -- the wind
			local q, s = fr(t / 5 + i / 3), floor(t / 5 + i / 3)
			return 1.1 - 1.2 * q, 0.12 + 0.26 * rnd(i * 5 + s) + 0.012 * sin(q * 7), 180, ends(q, 0.25)
		end },
		{ "feather", on = true, w = 0.05, n = 3, move = function(t, i)
			local q = fr(t / 14 + i / 3)
			return 1.08 - 1.16 * q, 0.2 + 0.09 * i + 0.035 * sin(q * 11 + i), 50 * sin(q * 9 + i) + i * 60, nil, nil, floor(t * 7 + i * 3) % 8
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

-- the sections (owner, 2026-12-23: "I really liked that look of the clouds, for other parts pf the game, even if its not
-- clouds"): the sky of blocks one flies through there, taken apart (tools/art/zone_scenes.py). Farthest is the painting with its
-- light; things float before it, a bank stands on either side, heaps drive by at the foot, single blocks tumble in the air. The
-- camera glides from side to side, and the nearer a thing is, the faster it passes. AIR: what blows there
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
local AIR = {
	{ falling("feather", 0.17, nil, 3, 9) },
	{ twinkling("glint", 0.16, { 255, 240, 170 }, 6) },
	{ { "bolt0", w = 0.34, x = -0.3, y = -0.2, move = function(t)
		return nil, nil, nil, flash(t, 9, 0.03)
	end }, rising("glint", 0.09, { 140, 240, 255 }, 5, 8) },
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
	{ falling("feather", 0.17, { 255, 236, 180 }, 4, 9) },
	{ twinkling("glint", 0.16, { 255, 224, 192 }, 8), shooting({ 255, 236, 214 }, 9) },
	{ rising("ember", 0.05, { 255, 206, 120 }, 10, 9), twinkling("glint", 0.12, { 140, 255, 232 }, 4) },
	{ falling("petal", 0.05, { 176, 255, 120 }, 6, 11), rising("glow", 0.08, { 255, 224, 120 }, 8, 10) },
	{ twinkling("glint", 0.15, { 255, 255, 236 }, 7), rising("glow", 0.06, { 220, 255, 250 }, 6, 9) },
	{ twinkling("glint", 0.15, { 255, 240, 190 }, 6), falling("feather", 0.16, { 255, 232, 240 }, 3, 9) },
}
-- what floats before the sky { piece, { its places: across, down, size }, how much faster than the sky it passes, turned over }
local isle, shrine, rock = { "isle", { { 0.245, 0.14, 1.15 }, { 0.36, 0.215, 0.36 } }, 0.02 }, { "shrine", { { 0.33, 0.115, 1.3 }, { 0.14, 0.19, 0.8 } }, 0.02 }, { "rock", { { 0.3, 0.17, 1.1 } }, 0.02 }
local FLOATS = {
	{ isle, { "isle", { { 0.755, 0.15, 1 } }, 0.025, true } },
	{ { "puff", { { 0.64, 0.215, 1.2 }, { 0.32, 0.29, 0.8 } }, 0.02 } },
	{},
	{ { "moon", { { 0.4, 0.175, 1.2 } }, 0.02 } },
	{},
	{},
	{ rock, { "rock2", { { 0.72, 0.1, 1.2 }, { 0.62, 0.25, 0.6 } }, 0.025 } },
	{},
	{ { "ring", { { 0.29, 0.265, 1 }, { 0.72, 0.285, 0.8 }, { 0.415, 0.06, 0.55 } }, 0.025 } },
	{ rock, { "rock", { { 0.71, 0.22, 0.9 } }, 0.025, true } },
	{ shrine, { "shrine", { { 0.68, 0.1, 1 }, { 0.86, 0.2, 1.4 } }, 0.025, true } },
	{},
	{ { "gear", { { 0.71, 0.11, 1.9 }, { 0.3, 0.1, 1.5 }, { 0.66, 0.2, 0.8 } }, 0.02 } },
	{},
	{ { "pearl", { { 0.68, 0.13, 1.1 }, { 0.33, 0.17, 0.9 }, { 0.36, 0.05, 0.7 } }, 0.025 } },
	{},
}
local STAR_Y = 0.1453 -- where what a sky is about stands, a third of the way down the painting
-- the light on the single blocks there
local HEAPS = { { 255, 255, 255 }, { 255, 206, 232 }, { 120, 150, 240 }, { 206, 220, 255 }, { 190, 200, 244 }, { 206, 120, 240 }, { 255, 140, 96 }, { 214, 238, 255 }, { 150, 96, 226 }, { 150, 92, 206 }, { 255, 232, 196 }, { 150, 236, 226 }, { 255, 196, 128 }, { 128, 216, 130 }, { 196, 250, 244 }, { 255, 212, 224 } }
for n = 1, #HEAPS do
	local key = string.format("zone_%02d_", n)
	local function side(t) -- where the camera is on its way from side to side, -1 .. 1
		return wave(t, 38, n * 0.17)
	end
	-- at: a card flatter than the painting keeps its middle; 9 and 10 keep the foot, or their bright horizon lies on the card's edge
	local back = { { cover = string.format("zone_sky_%02d", n), at = (n == 9 or n == 10) and 1 or 0.4 } }
	local function add(l)
		back[#back + 1] = l
	end
	for k, f in ipairs(FLOATS[n]) do
		local spots, deep = f[2], f[3]
		add({ key .. f[1], on = true, w = PLACE[key .. f[1]][3], n = #spots, flip = f[4], move = function(t, i)
			local q, p = spots[i + 1], k * 0.37 + i * 0.23
			return q[1] - deep * q[3] * side(t), q[2] + 0.006 * wave(t, 6 + 2 * i, p), 2 * wave(t, 9 + i, p), nil, q[3]
		end })
	end
	for _, bank in ipairs({ "l", "r" }) do
		local q = PLACE[key .. bank]
		add({ key .. bank, on = true, w = q[3], move = function(t)
			return q[1] - 0.045 * side(t), q[2] + 0.003 * wave(t, 11, n * 0.3)
		end })
	end
	if n == 6 then -- the wings of the star beat slowly about its heart
		local q = PLACE[key .. "wing"]
		for _, s in ipairs({ 1, -1 }) do
			add({ key .. "wing", on = true, w = q[3], x = 0.5, y = STAR_Y, flip = s < 0, pv = { s * (q[1] - 0.5), q[2] - STAR_Y }, move = function(t)
				return nil, nil, s * (1 + 3 * wave(t, 6))
			end })
		end
	end
	local low = PLACE[key .. "drive"]
	add({ key .. "drive", on = true, w = low[3], n = 2, move = function(t, i) -- drives by at the foot, the nearest of all
		return 1.4 - 1.8 * fr(t / 72 + n * 0.21 + i / 2) - 0.07 * side(t), low[2] + 0.05 + 0.004 * wave(t, 7, i / 2)
	end })
	add({ "block", on = true, w = 0.03, c = HEAPS[n], n = 5, move = function(t, i)
		local q = fr(t / (26 + 14 * rnd(i)) + rnd(i + 3))
		return 1.1 - 1.2 * q, 0.06 + 0.32 * rnd(i + 5) + 0.02 * wave(t, 8, i * 0.3), 30 * sin(t * 0.3 + i), nil, 0.6 + 0.8 * rnd(i + 1), floor(t * 6 + i * 5) % 16
	end })
	local function sway(t)
		return -0.018 * side(t), 0.008 * wave(t, 17, n * 0.3), 1.05
	end
	WORLDS["Section" .. n] = { rank = 40, still = 2, lit = NONE, cam = sway, back = back }
	WORLDS["Section" .. n .. "Low"] = { rank = 40, still = 2, lit = NONE, cam = function(t) -- the launch card's head hides the top: what the sky is about stands nearer, under the slider and right of the words
		local x, y = sway(t)
		return x + 0.14, y + 0.42, 1.3
	end, back = back }
	-- a card higher than wide shows a third of it: there the camera glides along the whole painting, the air stays before the lens
	local function glide(t)
		return -0.6 * side(t), 0, 1
	end
	local tall = {}
	for i, l in ipairs(back) do
		tall[i] = l
	end
	for _, l in ipairs(AIR[n]) do
		add(l)
		local own = {}
		for k, v in pairs(l) do
			own[k] = v
		end
		own.move = function(t, i)
			local x, y, r, a, k, f = l.move(t, i)
			return (x or l.x) - glide(t), y or l.y, r, a, k, f
		end
		tall[#tall + 1] = own
	end
	WORLDS["Section" .. n .. "Tall"] = { rank = 40, still = 2, lit = NONE, cam = glide, back = tall }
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

-- Frostfall (owner, 2026-12-24): Boreas' winter sky behind the event's window, his banner and his card in the pill. It stands
-- behind cards and words, so it is quiet: pale block clouds, a faint band of northern light, a few flakes sinking
local function snowing(art, w, n, secs, from, a)
	return { art, w = w, a = a, n = n, move = function(t, i)
		i = i + from
		local q = fr(t / (secs * (0.8 + 0.5 * rnd(i))) + rnd(i + 3))
		return 1.3 * (rnd(i + 7) - 0.5) + 0.02 * wave(t, 5, rnd(i)), 0.94 * (q - 0.5), nil, ends(q, 0.06), 0.6 + 0.8 * rnd(i + 1)
	end }
end
local function shelf(art, w, y, secs, c, a) -- a bank along the painting's foot, so it lies at the foot of every shape
	return { art, on = true, w = w, c = c, a = a, n = 3, move = function(t, i)
		return 0.5 + w * (1.5 - 3 * fr(t / secs + i / 3)), y
	end }
end
WORLDS.WindowFrost = { rank = 45, still = 3, lit = NONE,
	back = {
		{ cover = "sky_rare", at = 1, c = { 226, 240, 255 } },
		{ "aurora0", w = 1.3, n = 2, a = 0.42, move = function(t, i)
			return 1.3 - 2.6 * fr(t / 70 + i / 2), -0.1 + 0.015 * wave(t, 9)
		end },
		shelf("cloud_bank", 0.7, 0.95, 90, nil, 0.85),
		shelf("cloud_mid", 0.52, 0.995, 60, { 226, 240, 255 }),
		snowing("glow", 0.024, 18, 17, 0),
		snowing("glint", 0.05, 5, 21, 40, 0.8),
	},
}

-- The Winter Egg's card (UI/EggCard): the same land by night, under green and violet northern lights
WORLDS.WindowEgg = { rank = 45, still = 3, lit = NONE,
	back = {
		{ cover = "sky_rare", at = 1, c = { 84, 92, 206 } },
		{ "aurora0", w = 1.3, n = 2, a = 0.75, c = { 130, 255, 214 }, move = function(t, i)
			return 1.3 - 2.6 * fr(t / 60 + i / 2), -0.1 + 0.015 * wave(t, 9)
		end },
		{ "aurora1", w = 1.1, n = 2, a = 0.5, c = { 190, 140, 255 }, move = function(t, i)
			return -1.1 + 2.2 * fr(t / 74 + i / 2), -0.02 + 0.015 * wave(t, 11)
		end },
		shelf("cloud_bank", 0.7, 0.95, 90, { 140, 158, 250 }, 0.9),
		shelf("cloud_mid", 0.52, 0.995, 60, { 112, 128, 236 }),
		snowing("glow", 0.024, 18, 17, 0),
		snowing("glint", 0.05, 7, 21, 40, 0.9),
	},
}

-- The airship's card (UI/AirshipCard): the clouds it sails through. Ship: far ones racing by behind it; ShipSea: the sea of clouds before
-- its keel, which goes on, darker, under the words
local function racing(w, y, secs, from, n, c, a)
	return { "cloud_mid", w = w, c = c, a = a, n = n, move = function(t, i)
		return 0.8 - 1.6 * fr(t / secs + from + i / n), y + 0.008 * wave(t, 5, from + i * 0.4)
	end }
end
local function swell(y, secs, c) -- a row of it, two pictures long
	return { "ship_bank", w = 1.3, c = c, n = 2, move = function(t, i)
		return 1.3 - 2.6 * fr(t / secs + i / 2), y + 0.007 * wave(t, 6 + y * 9, y)
	end }
end
WORLDS.WindowShip = { rank = 45, still = 3, lit = NONE,
	back = {
		racing(0.24, -0.22, 26, 0.1, 2, { 120, 130, 255 }, 0.75),
		racing(0.34, -0.12, 17, 0.4, 2, { 134, 160, 255 }, 0.85),
		swell(0.0, 30, { 126, 150, 255 }),
	},
}
WORLDS.WindowShipSea = { rank = 45, still = 3, lit = NONE,
	back = {
		swell(0.09, 15, { 214, 226, 255 }),
		swell(0.17, 21, { 122, 158, 255 }),
		swell(0.25, 28, { 92, 116, 246 }),
		swell(0.33, 36, { 78, 82, 226 }),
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
	Pets = { "#3DBCF0", "#A7E0E1", "#B6EC91" }, Index = { "#544372", "#715B9C", "#514CA5" }, Wings = { "#3C89EC", "#BAD0F1", "#BED3F0" },
	Workshop = { "#3F98F4", "#CAE2FA", "#D6EBFF" }, AutoDelete = { "#6D26BB", "#7528C0", "#5C20BC" },
	Solar = { "#CA5029", "#DC7435", "#EC7B20" }, Storm = { "#352378", "#403472", "#5C3A99" }, Eclipse = { "#782D91", "#7B42AD", "#3B29A2" },
	Frost = { "#3B7AD0", "#7FC0F2", "#D6EAFB" }, Egg = { "#22307E", "#3F55B4", "#7F8FE2" },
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

-- Every section runs on the one clock since the game began (Phase 0), so it is never seen to start again
function WindowScene.Section(frame, id, corner, view) -- view: "Low" behind the launch card's slider
	-- a group since 2026-12-22: a cloud at the foot was cut square there and showed outside the card's round corners
	local m = TierScene.Mount(frame, "Section" .. id .. (view or ""), { Group = true, First = false, Corner = corner, Level = 3, Focus = Vector2.new(0.5, 0.5), ZIndex = 0, Phase = 0 })
	local function shape()
		local s = m.Frame.AbsoluteSize
		m.Set("Section" .. id .. (view or if s.X < s.Y then "Tall" else ""))
	end
	function m.Go(other) -- to another section
		id = other
		shape()
	end
	m.Frame:GetPropertyChangedSignal("AbsoluteSize"):Connect(shape) -- its own frame, not the one it lies in: that may live on after it
	shape()
	return m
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
	for _, name in { "tier_sky", "tier_breeze", "scene_pets", "pets_bits", "scene_index", "index_bits", "scene_road", "road_bits", "scene_bits", "fig_shop", "ray_soft", "pat_coin", "pat_note", "pat_clover", "pat_star", "pat_paw", "pat_tune", "pat_cash", "pat_sack", "pat_hoard", "pat_money", "pat_wing", "pat_luck", "pat_sky", "pat_party", "load_near", "scene_wind", "wind_bits", "scene_eye", "load_mid", "tier_cloud", "ui_cloud_a", "ui_cloud_b" } do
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
