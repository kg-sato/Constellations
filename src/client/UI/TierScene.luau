--!nocheck
-- TierScene: the moving world behind a pet, one for each of the 15 rarities and the 6 of event pets (docs/FILM_PLAN.md, "Moving card background").
-- It fills a grid tile, a stat card or a whole window from the same description: a small tile shows the shapes that name
-- the tier, a card shows every layer. The rarer the tier, the more there is, and from Legendary up the pet's own colours
-- tint the light. All pictures come from tools/art/tier_props.py, tier_paint.py and tier_pack.py (TierArt).
--
--   local scene = TierScene.Mount(frame, rarity, o)   -> { Set, Pause, Play, Destroy, Frame }
--   o: Species (its colours tint Legendary and up), Front (a frame over the pet, for what lies at its feet), Focus
--      (Vector2, the pet's middle in the frame, 0.5, 0.45), Scale (1: how large the world is against the frame's short
--      side), ZIndex, Corner (the frame's UICorner scale, 0.16), Group (true for a frame that is turned or stands alone: a
--      CanvasGroup rounds the corners there), First (false for a group that is one of a row: the window behind them is
--      built before them), Level (1 .. 3, else from the size on screen), Phase (seconds), FrontZIndex,
--      After (os.clock() time: until then, and while it only flies past in a scroll, its sky stands there alone, one still
--      picture; then the layers come in under it. So a full grid opens and scrolls as fast as one with plain tiles),
--      Edge (a tile that neither turns nor stands alone: the UIGradient of its bezel, Kit.tsrTile's Rim. A Frame cuts its
--      children square, so a picture of the four corners in the bezel's colours covers them; from Legendary up a light
--      runs on that bezel)
--   scene.Set(rarity, species) changes the world (nil clears it); a hidden or scrolled-away scene costs nothing.
--
-- One clock moves every scene that is on screen (drive, below). Reduced Motion shows one chosen still of each world, Performance Mode moves them half as often.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local TierArt = require(script.Parent:WaitForChild("TierArt"))
TierArt.haloring = { "vfx_ring_hd", 0, 0, 512, 512, 1, 1 }

local TierScene = {}
local CENTER = Vector2.new(0.5, 0.5)

-------------------------------------------------------------------------------------------------------- the 15 worlds
-- Plain Lua 5.1 between the two marks: tools/art/tier_preview.py runs this block outside Studio to draw the worlds.
-- Places and sizes are in units of the frame's short side, from the pet's middle (x right, y down). A layer is
--   { art, w = width, x, y, r, a = alpha, c = { r, g, b }, tint = share of the pet's colour, of = which of its colours,
--     n = copies (one number, or one for each level of detail), lv = the lowest level that shows it, foot = true (only
--     where the frame goes on below the pet, a stat card, at every level: no card stands on a bare colour), flip, pv = { x, y }
--     (from the point it turns about to its middle), move = function(t, i) return x, y, turn, alpha, size, frame end }
--   { cover = art, move } the same, but as large as the frame needs and set in its middle
--   { strip = art, p = the width of one repeat, y = its top edge, h = height, bob = how far it may dip, move = function(t)
--     return repeats, dip end }: slides through its picture; { sand = art, edge = -1 or 1, w, p, move } does so upward
--   { pan = art, move = function(t) return across, down (0 .. 1) end }: a wide painting over the whole frame, sliding inside it
--   { tile = art, p, move } repeats both ways; { fill = { r, g, b }, mid, to, y } is ground from y to the foot
--     of a tall card (a tile ends above it)
-- a cover may name the height it keeps when the frame cuts it (at, 0 top .. 1 foot) or turn (spin), and a layer with `on`
-- stands on that painting: its places and sizes are in the painting's widths, from its top left corner.
-- A world may have a cam(t) -> x, y, size, which moves all of it, and a rank instead of its tier (who holds still first).
-- nil from move leaves that part as it is. `still` is the second Reduced Motion shows.
-- 2026-12-22, evening (owner: "make sure that it doesnt steal from the limelight of the pets but its not poor quality
-- aswell"): each tier keeps every piece of its world, but it lies back. It moves slowly, what stands behind the pet is softer,
-- the light round the pet (lit) smooths it further, and what used to fly across the pet passes behind it.
--[[worlds]]
local sin, cos, pi, floor, abs, min, max, sqrt = math.sin, math.cos, math.pi, math.floor, math.abs, math.min, math.max, math.sqrt
local TAU = pi * 2
local function fr(x)
	return x - floor(x)
end
local function ss(a, b, x)
	local q = min(1, max(0, (x - a) / (b - a)))
	return q * q * (3 - 2 * q)
end
local function rnd(i) -- the same number for the same i, 0 .. 1
	return fr(sin(i * 12.9898 + 4.1) * 43758.5453)
end
local function wave(t, p, ph)
	return sin((t / p + (ph or 0)) * TAU)
end
local function ends(q, k) -- fades a path in and out over the first and last k of it
	return ss(0, k, q) * (1 - ss(1 - k, 1, q))
end
local function tick(t, p) -- whole steps, each with a small overshoot, like a clock's hand
	local n, q = floor(t / p), fr(t / p) * p
	local k = min(1, q / 0.34)
	return n + 1 - (1 - k) * (1 - k) * cos(k * 9)
end
local function flash(t, p, at) -- lightning: a hit, a gap, a second hit that dies away
	local d = fr(t / p - at) * p
	if d < 0.07 then
		return 1
	elseif d < 0.12 then
		return 0.12
	elseif d < 0.42 then
		return (0.42 - d) / 0.3
	end
	return 0
end
local function gust(t) -- the wind of Uncommon comes in long pushes, 0 .. 1
	local g = 0.5 + 0.5 * wave(t, 7)
	return g * g
end

local WORLDS = {}

local function glide(t, i) -- a gull: a few beats of its wings, then a long glide on the breeze
	local q, b = fr(t / (14 + 3 * i) + i * 0.37), fr(t / 5.2 + i * 0.43)
	local up = b < 0.4 and ss(0, 0.4, b) or (1 - b) / 0.6
	return -0.8 + 1.6 * q, -0.32 + 0.14 * (i % 3) - 0.08 * up, 6 - 12 * up, nil, i == 0 and 1 or 0.72 - 0.1 * i, b < 0.4 and floor(t * 11 + i * 3) % 8 or 2
end
WORLDS.Common = { sky = "sky_breeze", still = 4, lit = { 214, 236, 255, 0.75 },
	back = {
		{ "cloud_small", w = 0.66, a = 0.7, c = { 206, 220, 242 }, n = 2, move = function(t, i)
			return -1 + 2 * fr(t / 40 + i / 2), -0.34 + 0.15 * i
		end },
		{ "gull", w = 0.27, a = 0.85, n = { 2, 3, 3 }, move = glide },
		{ "cloud_mid", w = 1.15, a = 0.75, n = 2, move = function(t, i)
			return -1.2 + 2.4 * fr(t / 32 + i / 2 + 0.2), 0.08 + 0.15 * (i % 2)
		end },
		{ "feather", w = 0.36, a = 0.9, n = { 1, 1, 2 }, move = function(t, i)
			local q = fr(t / 16 + i * 0.5)
			local s = q * 3.2 * TAU
			return -0.3 + 0.62 * (i % 2) + 0.17 * sin(s), -0.62 + 1.3 * q + 0.035 * cos(2 * s), 26 * cos(s), nil, nil, floor(2.5 + 2.4 * sin(s + 0.6))
		end },
	},
	front = {
		{ "cloud_near", w = 1.05, a = 0.98, n = 2, move = function(t, i)
			return -1.1 + 2.2 * fr(t / 20 + i / 2), 0.52
		end },
		{ "cloud_big", w = 1.4, foot = true, n = 2, move = function(t, i)
			return 1.5 - 3 * fr(t / 36 + i / 2), 0.96
		end },
	},
}

local function leaf(size, speed) -- blown across: it dips and turns over on its way
	return function(t, i)
		local q = fr(t / speed + rnd(i) + 0.05 * wave(t, 7, -0.25))
		local y = -0.4 + 0.86 * rnd(i + 7)
		return -0.72 + 1.44 * q, y + 0.13 * sin(q * 7 + i * 2) + 0.12 * q, 40 * sin(q * 9 + i) + i * 60, nil, size * (0.8 + 0.4 * rnd(i + 3)), floor(t * (3 + 2 * rnd(i)) + i * 3) % 8
	end
end
local function blade(x, k) -- grass bends from its foot with the wind, a little later further right
	return function(t)
		return x, nil, 4 + 14 * gust(t - x * 0.7) * k
	end
end
local function sway(at, k) -- a branch gives way to the same wind and swings back
	return function(t)
		return nil, nil, at - k * gust(t + 0.4)
	end
end
WORLDS.Uncommon = { sky = "sky_uncommon", still = 2, lit = { 206, 244, 160, 0.7 },
	back = {
		{ "branch", w = 0.8, x = 0.6, y = -0.46, a = 0.9, flip = true, c = { 150, 186, 160 }, pv = { -0.4, 0.05 }, move = sway(-7, 5) },
		{ "branch", w = 0.96, x = -0.62, y = -0.48, a = 0.9, pv = { 0.48, 0.06 }, move = sway(11, 8) },
		{ "gust", w = 0.95, a = 0.45, n = { 1, 2, 3 }, move = function(t, i)
			local q = fr(t / 10 + i * 0.37)
			return -1.15 + 2.3 * q, -0.3 + 0.24 * ((i * 2) % 3), 0, ends(q, 0.25)
		end },
		{ "leaf0", w = 0.17, a = 0.8, n = { 3, 4, 8 }, move = leaf(1, 13) },
		{ "leaf1", w = 0.16, a = 0.8, n = { 1, 3, 6 }, move = leaf(1, 16) },
		{ "leaf0", w = 0.24, a = 0.9, n = { 1, 1, 2 }, move = function(t, i)
			local q = fr(t / 9 + i * 0.5)
			return -0.8 + 1.6 * q, 0.12 + 0.3 * (i % 2) - 0.32 * sin(q * pi), t * 66, nil, nil, floor(t * 5) % 8
		end },
	},
	front = {
		{ fill = { 58, 158, 58 }, to = { 16, 74, 40 }, y = 0.48 },
		{ "tuft1", w = 0.46, y = 0.57, c = { 190, 220, 190 }, lv = 3, flip = true, pv = { 0, -0.16 }, move = blade(-0.35, 0.8) }, -- its daisy beside the pet
		{ "tuft0", w = 0.46, y = 0.57, c = { 190, 220, 190 }, lv = 3, pv = { 0, -0.16 }, move = blade(0.2, 0.8) },
		{ "tuft0", w = 0.5, y = 0.585, pv = { 0, -0.17 }, move = blade(-0.28, 1) },
		{ "tuft2", w = 0.44, y = 0.6, pv = { 0, -0.15 }, move = blade(0.02, 0.9) },
		{ "tuft1", w = 0.5, y = 0.585, pv = { 0, -0.17 }, move = blade(0.36, 1.1) },
		{ "glow", w = 1.3, c = { 214, 255, 120 }, a = 0.3, foot = true, move = function(t) -- a patch of sun crosses the meadow
			return -1.1 + 2.2 * fr(t / 20), 0.78
		end },
		{ "tuft2", w = 0.62, y = 0.84, c = { 116, 160, 128 }, foot = true, pv = { 0, -0.2 }, move = blade(-0.24, 1) },
		{ "tuft0", w = 0.66, y = 0.86, c = { 116, 160, 128 }, foot = true, pv = { 0, -0.2 }, move = blade(0.28, 1.1) },
		{ "tuft0", w = 0.86, y = 1.16, c = { 70, 118, 92 }, foot = true, pv = { 0, -0.27 }, move = blade(-0.33, 1.2) },
		{ "tuft2", w = 0.84, y = 1.17, c = { 70, 118, 92 }, foot = true, pv = { 0, -0.27 }, move = blade(0.2, 1.2) },
	},
}

WORLDS.Rare = { sky = "sky_rare", still = 1, lit = { 120, 184, 246, 0.7 },
	back = {
		{ "cloud_mid", w = 1.2, c = { 84, 122, 200 }, n = 2, move = function(t, i) -- the clouds it rains from
			return 1.25 - 2.5 * fr(t / 36 + i / 2), -0.42 + 0.07 * i
		end },
		{ tile = "rain", p = 0.8, a = 0.45, move = function(t)
			return -fr(t / 3.6), fr(t / 0.9)
		end },
		{ strip = "wave1", p = 1.55, y = -0.22, bob = 0.03, a = 0.6, c = { 122, 170, 236 }, move = function(t) -- a swell far behind the pet
			return t / 20, 0.03 * wave(t, 8)
		end },
		{ strip = "wave1", p = 1.3, y = -0.02, bob = 0.03, a = 0.85, c = { 138, 186, 244 }, lv = 2, move = function(t)
			return -t / 16, 0.03 * wave(t, 7)
		end },
	},
	front = {
		{ fill = { 30, 58, 150 }, mid = { 24, 44, 118 }, to = { 6, 18, 66 }, y = 0.74 },
		{ strip = "wave0", p = 1.05, y = 0.21, bob = 0.035, c = { 232, 242, 254 }, move = function(t)
			return t / 10, 0.035 * wave(t, 5)
		end },
		{ strip = "wave1", p = 1.4, y = 0.56, bob = 0.05, c = { 104, 148, 224 }, foot = true, move = function(t) -- the near swell
			return -t / 8, 0.05 * wave(t, 6)
		end },
		{ "ripple", w = 0.36, lv = 2, n = { 0, 3, 5 }, move = function(t, i)
			local q = fr(t / 3.6 + rnd(i))
			local s = floor(t / 3.6 + rnd(i))
			return -0.45 + 0.9 * rnd(i * 3 + s), 0.47 + 0.07 * rnd(i + s * 5), 0, 0.9 * (1 - q), 0.15 + 0.95 * sqrt(q)
		end },
	},
}

WORLDS.Epic = { sky = "sky_epic", still = 0.1, lit = { 172, 122, 248, 0.7 },
	back = {
		{ "glow", w = 2.8, a = 0.3, c = { 206, 160, 255 }, move = function(t)
			return 0, -0.1, nil, max(flash(t, 11, 0.004), flash(t, 11, 0.5))
		end },
		{ "bank_storm", w = 2.1, r = 180, c = { 170, 160, 190 }, n = 2, move = function(t, i)
			return 1.9 - 3.8 * fr(t / 34 + i / 2), -0.36
		end },
		{ "funnel", w = 0.92, y = -0.09, a = 0.6, move = function(t) -- it stands beside the pet and leans over slowly
			return -0.28 + 0.07 * wave(t, 11), nil, 6 * wave(t, 11, 0.25), nil, nil, floor(t * 7) % 8
		end },
		{ "bolt0", w = 0.56, x = -0.42, y = -0.04, a = 0.7, move = function(t) -- far off, now at one side, now at the other
			return nil, nil, nil, flash(t, 11, 0.004)
		end },
		{ "bolt2", w = 0.56, x = 0.42, y = -0.02, a = 0.7, move = function(t)
			return nil, nil, nil, flash(t, 11, 0.5)
		end },
		{ "bolt3", w = 0.46, lv = 3, y = -0.1, a = 0.7, move = function(t)
			return 0.42 - 0.84 * (floor(t / 13) % 2), nil, nil, flash(t, 13, 0.3)
		end },
		{ "leaf1", w = 0.1, c = { 150, 110, 200 }, n = { 3, 5, 8 }, move = function(t, i) -- torn off and carried round
			local q = t / (6 + 3 * rnd(i)) + rnd(i + 2)
			return 0.46 * cos(q * TAU) + 0.05 * wave(t, 11), -0.3 + 0.6 * rnd(i + 5) + 0.07 * sin(q * TAU), q * 360, ss(-0.35, 0.1, sin(q * TAU)), nil, floor(t * 5 + i) % 8
		end },
		{ "bank_storm", w = 1.9, r = 180, n = 2, move = function(t, i) -- the wall cloud the funnel hangs from
			return -1.7 + 3.4 * fr(t / 24 + i / 2), -0.43
		end },
	},
	front = {
		{ fill = { 72, 40, 128 }, mid = { 44, 22, 92 }, to = { 18, 8, 46 }, y = 0.42 },
		{ "bank_storm", w = 1.8, n = 2, move = function(t, i)
			return 1.6 - 3.2 * fr(t / 20 + i / 2), 0.5
		end },
		{ "bank_storm", w = 2.4, foot = true, n = 2, move = function(t, i)
			return -2.1 + 4.2 * fr(t / 26 + i / 2), 0.76
		end },
		{ "glow", w = 1.5, c = { 186, 130, 255 }, foot = true, move = function(t) -- lightning inside the clouds
			return -0.35 + 0.7 * rnd(floor(t / 11)), 0.98, nil, 0.6 * flash(t, 11, 0.25)
		end },
		{ "bank_storm", w = 3, c = { 150, 132, 190 }, foot = true, n = 2, move = function(t, i)
			return 2.5 - 5 * fr(t / 40 + i / 2), 1.06
		end },
	},
}

WORLDS.Legendary = { sky = "sky_legendary", still = 3.2, lit = { 255, 220, 134, 0.75 },
	back = {
		{ "rays", w = 2.4, y = -0.06, a = 0.8, c = { 255, 244, 190 }, tint = 0.18, of = "Accent", move = function(t)
			return nil, nil, t * 5
		end },
		-- two rows of a temple seen through each other, in perspective, gliding by behind the pet
		{ "column", w = 0.26, y = 0.14, a = 0.55, c = { 255, 212, 146 }, n = 4, move = function(t, i)
			return 0.65 * (1.44 - 2.88 * fr(t / 56 + i / 4 + 0.125))
		end },
		{ "column", w = 0.4, y = 0, a = 0.6, c = { 255, 226, 172 }, n = 3, move = function(t, i)
			return 1.08 - 2.16 * fr(t / 44 + i / 3)
		end },
		{ "glint", w = 0.15, c = { 255, 244, 190 }, tint = 0.35, of = "Accent", n = { 3, 7, 14 }, move = function(t, i) -- gold dust rising
			local q = fr(t / (9 + 4 * rnd(i)) + rnd(i + 1))
			return -0.5 + rnd(i + 4) + 0.04 * sin(t + i), 0.52 - 1.1 * q, 0, ends(q, 0.2) * (0.55 + 0.45 * sin(t * 2.4 + i * 2)), 0.6 + 0.7 * rnd(i + 9)
		end },
	},
	front = {
		{ fill = { 250, 206, 120 }, mid = { 240, 164, 58 }, to = { 150, 78, 14 }, y = 0.34 },
		{ "bank_gold", w = 1.95, n = 2, move = function(t, i)
			return 1.7 - 3.4 * fr(t / 32 + i / 2), 0.47
		end },
		{ "bank_gold", w = 2.5, c = { 255, 226, 170 }, foot = true, n = 2, move = function(t, i)
			return -2.2 + 4.4 * fr(t / 28 + i / 2), 0.78
		end },
		{ "bank_gold", w = 3.1, c = { 240, 184, 112 }, foot = true, n = 2, move = function(t, i)
			return 2.6 - 5.2 * fr(t / 40 + i / 2), 1.08
		end },
	},
}

local function flame(i)
	return { "flamering", w = 0.73, x = 0.362 * (i < 2 and 1 or -1), y = 0.362 * ((i == 1 or i == 2) and 1 or -1), r = -90 + 90 * i, a = 0.95, c = { 255, 212, 176 }, move = function(t)
		return nil, nil, nil, nil, nil, floor(t * 7) % 16
	end }
end
local function cinder(top)
	return function(t, i)
		local q = fr(t / (6 + 3 * rnd(i)) + rnd(i + 1))
		return -0.5 + rnd(i + 4) + 0.09 * sin(q * 9 + i), 0.56 - top * q, 0, ends(q, 0.18), (1 - 0.6 * q) * (0.6 + 0.8 * rnd(i + 8))
	end
end
WORLDS.Mythic = { sky = "sky_mythic", still = 1, lit = { 248, 56, 74, 0.72 },
	back = {
		{ "ember", w = 0.12, n = { 3, 5, 9 }, move = cinder(1.15) },
		{ "corona", w = 1.52, a = 0.95, c = { 255, 212, 176 }, move = function(t) -- the ring of fire stands round the pet, near the frame's edges
			return nil, nil, t * 3, nil, 1 + 0.02 * wave(t, 6)
		end },
		flame(0), flame(1), flame(2), flame(3),
		{ "ember", w = 0.17, tint = 0.3, of = "Accent", n = { 3, 5, 9 }, move = cinder(1) },
	},
	front = {
		{ strip = "fireroad", p = 0.72, y = 0.64, h = 0.34, c = { 255, 176, 190 }, foot = true, move = function(t) -- what the eclipse has set on fire below
			return t / 16
		end },
		{ strip = "fireroad", p = 0.95, y = 0.82, h = 0.44, c = { 206, 70, 130 }, foot = true, move = function(t)
			return t / 11
		end },
	},
}

local function down(k) -- a white feather that takes its time
	return function(t, i)
		local q = fr(t / (9 + 3 * rnd(i)) + rnd(i + 2))
		local s = q * 2.6 * TAU + i
		return (-0.42 + 0.84 * fr(i * 0.618 + 0.1)) + 0.12 * sin(s), -0.64 + 1.36 * q, 30 * cos(s) + 12 * i, nil, k, floor(3.5 + 3.4 * sin(s + 0.5))
	end
end
local function beat(side) -- one slow stroke in 9 s: down fast, up slowly
	return function(t)
		local q = fr(t / 9)
		local k = q < 0.4 and ss(0, 0.4, q) or 1 - ss(0.4, 1, q)
		return 0.13 * side, 0.12 - 0.03 * k, side * (-12 + 30 * k)
	end
end
WORLDS.Sacred = { sky = "sky_sacred", still = 1.2, lit = { 255, 252, 236, 0.85 },
	back = {
		{ "rays", w = 2.2, a = 0.6, c = { 255, 255, 255 }, tint = 0.2, of = "Accent", move = function(t)
			return nil, nil, -t * 4
		end },
		{ "rose", w = 1.5, y = 1.02, a = 0.36, foot = true, move = function(t) -- the window's light on the floor
			return nil, nil, -t * 3
		end },
		{ "rose", w = 1.2, y = -0.03, a = 0.65, move = function(t)
			return nil, nil, t * 3
		end },
		{ "wing", w = 0.66, a = 0.7, c = { 255, 250, 236 }, pv = { 0.33, -0.14 }, move = beat(1) },
		{ "wing", w = 0.66, a = 0.7, c = { 255, 250, 236 }, flip = true, pv = { -0.33, -0.14 }, move = beat(-1) },
		{ "feather", w = 0.27, a = 0.85, n = { 1, 2, 5 }, move = down(1) },
		{ "feather", w = 0.34, a = 0.85, n = { 2, 2, 3 }, move = down(1.1) },
	},
	front = {},
}

WORLDS.Divine = { sky = "sky_divine", still = 0.8, lit = { 255, 210, 120, 0.8 },
	back = {
		{ "firewheel", w = 0.9, x = 0.36, y = -0.27, a = 0.7, c = { 255, 222, 164 }, move = function(t)
			return nil, nil, t * 14
		end },
		{ "wheel", w = 0.58, x = 0.36, y = -0.27, a = 0.8, c = { 255, 222, 164 }, move = function(t)
			return nil, nil, t * 11
		end },
		{ "firewheel", w = 1.9, x = -0.16, y = 0.08, a = 0.75, c = { 255, 216, 152 }, move = function(t)
			return nil, nil, t * 12
		end },
		{ "wheel", w = 1.24, x = -0.16, y = 0.08, a = 0.8, c = { 255, 216, 152 }, move = function(t) -- the sun's chariot rolls slowly
			return nil, nil, t * 8
		end },
		{ "comet", w = 0.62, a = 0.7, move = function(t) -- a flare leaps over behind the pet
			local q = min(1, fr(t / 10) * 2.4)
			local a = (1.12 - 1.24 * q) * pi
			return 0.62 * cos(a), 0.2 - 0.6 * sin(a), 90 - a / pi * 180, ends(q, 0.12)
		end },
	},
	front = {
		{ fill = { 250, 158, 52 }, mid = { 244, 128, 28 }, to = { 110, 16, 8 }, y = 0.36 },
		{ strip = "fireroad", p = 1.1, y = 0.26, h = 0.42, move = function(t)
			return t / 7
		end },
		{ strip = "fireroad", p = 1.7, y = 0.54, h = 0.6, c = { 236, 120, 70 }, foot = true, move = function(t)
			return t / 6 + 0.4
		end },
		{ "ember", w = 0.15, tint = 0.3, of = "Accent", n = { 2, 4, 9 }, move = function(t, i) -- sparks blown back along the road, below the pet
			local q = fr(t / (5 + 3 * rnd(i)) + rnd(i + 1))
			return 0.6 - 1.25 * q, 0.5 - 0.16 * rnd(i + 5) * q, 0, ends(q, 0.2), 0.5 + 0.7 * rnd(i + 9)
		end },
	},
}

local function moonrise(t) -- it rises on the left, crosses over above the pet and sets on the right
	local q = fr(t / 50 + 0.2)
	local a = (1.14 - 1.28 * q) * pi
	return 0.42 * cos(a), 0.1 - 0.48 * sin(a), -14 + 28 * q
end
WORLDS.Celestial = { sky = "sky_celestial", still = 3, lit = { 122, 140, 234, 0.52 },
	back = {
		{ tile = "stars", p = 0.9, a = 0.85, move = function(t)
			return fr(t / 90), 0
		end },
		{ strip = "aurora1", p = 1.5, y = -0.95, a = 0.75, tint = 0.25, of = "Accent", move = function(t)
			return -t / 34, 0.04 * wave(t, 11)
		end },
		{ strip = "aurora0", p = 1.15, y = -0.78, a = 0.8, move = function(t)
			return t / 26, 0.05 * wave(t, 9)
		end },
		{ "glow", w = 1.6, c = { 176, 190, 255 }, a = 0.7, move = function(t)
			local x, y = moonrise(t)
			return x, y
		end },
		{ "moon", w = 0.7, a = 0.9, move = moonrise },
		{ "shoot", w = 0.8, n = { 1, 2, 3 }, move = function(t, i)
			local p = 9 + 3 * i
			local q, s = fr(t / p + rnd(i)), floor(t / p + rnd(i))
			local d = min(1, q * p / 1.6)
			return -0.75 + 0.5 * rnd(s + i * 3) + 1.5 * d, -0.5 + 0.3 * rnd(s * 2 + i) + 0.55 * d, 20, d < 1 and 0.8 * ends(d, 0.25) or 0
		end },
		{ "mote", w = 0.05, c = { 220, 232, 255 }, tint = 0.4, of = "Accent", lv = 2, n = { 0, 5, 12 }, move = function(t, i)
			return -0.5 + rnd(i) + 0.03 * wave(t, 12, rnd(i + 3)), -0.42 + 0.9 * rnd(i + 5) + 0.05 * wave(t, 16, rnd(i + 1)), 0, 0.35 + 0.65 * (0.5 + 0.5 * wave(t, 6, rnd(i + 8)))
		end },
		{ "bank_night", w = 2, n = 2, lv = 2, move = function(t, i)
			return -1.8 + 3.6 * fr(t / 44 + i / 2), 0.4
		end },
	},
	front = {
		{ fill = { 34, 42, 130 }, mid = { 20, 24, 86 }, to = { 6, 8, 36 }, y = 0.42 },
		{ "bank_night", w = 1.7, n = 2, move = function(t, i)
			return 1.5 - 3 * fr(t / 30 + i / 2), 0.5
		end },
		{ "bank_night", w = 2.3, c = { 150, 160, 212 }, foot = true, n = 2, move = function(t, i)
			return -2.05 + 4.1 * fr(t / 26 + i / 2), 0.8
		end },
		{ "bank_night", w = 3, c = { 104, 116, 178 }, foot = true, n = 2, move = function(t, i)
			return 2.5 - 5 * fr(t / 38 + i / 2), 1.08
		end },
		{ "glint", w = 0.1, c = { 200, 214, 255 }, foot = true, n = 7, move = function(t, i) -- stars that shine back from between the clouds
			return -0.45 + 0.9 * fr(i * 0.618 + 0.2), 0.68 + 0.44 * rnd(i + 2), 0, 0.5 + 0.5 * wave(t, 5 + 2 * rnd(i), rnd(i + 5))
		end },
	},
}

WORLDS.Eternal = { sky = "sky_eternal", still = 0.7, lit = { 250, 172, 116, 0.7 },
	back = {
		{ "gear", w = 1.15, x = 0.3, y = 1.06, a = 0.5, c = { 150, 60, 62 }, foot = true, move = function(t)
			return nil, nil, -tick(t, 2) * 7.5
		end },
		{ "gear", w = 0.62, x = -0.42, y = 0.86, a = 0.5, c = { 150, 60, 62 }, foot = true, move = function(t)
			return nil, nil, tick(t, 2) * 15 + 6
		end },
		{ "gear", w = 0.6, x = 0.44, y = 0.42, a = 0.7, c = { 214, 150, 130 }, move = function(t)
			return nil, nil, tick(t, 2) * 15
		end },
		{ "gear", w = 0.44, x = -0.46, y = -0.36, a = 0.7, c = { 214, 150, 130 }, move = function(t)
			return nil, nil, -tick(t, 2) * 20
		end },
		{ "clock", w = 1.32, a = 0.7, move = function(t)
			return nil, nil, -tick(t, 2) * 6
		end },
		{ "hand_hour", w = 0.33, a = 0.65, move = function(t)
			return nil, nil, -tick(t, 2) * 30 - 60
		end },
		{ "hand_minute", w = 0.35, a = 0.65, move = function(t)
			return nil, nil, tick(t + 1, 2) * 60 + 25
		end },
		{ sand = "sand", edge = -1, w = 0.17, p = 1.1, a = 0.55, move = function(t) -- upward: time runs back
			return t / 9
		end },
		{ sand = "sand", edge = 1, w = 0.17, p = 1.1, a = 0.55, move = function(t)
			return t / 11 + 0.4
		end },
		{ "mote", w = 0.06, c = { 255, 214, 130 }, tint = 0.3, of = "Accent", n = { 3, 6, 12 }, move = function(t, i) -- grains that stop on every tick
			local q = fr(tick(t, 2) * 0.12 + rnd(i))
			return -0.48 + 0.96 * rnd(i + 3), 0.55 - 1.12 * q, 0, ends(q, 0.15), 0.6 + 0.8 * rnd(i + 6)
		end },
	},
	front = {},
}

local function pass(ph, dir, p, side) -- a planet comes out of the galaxy's heart and swings past close by
	return function(t)
		local q = fr(t / p + ph)
		local s = q * q * q
		local a = (dir + side * 70 * (1 - q)) * pi / 180
		return (0.1 + 1.15 * s) * cos(a), (0.1 + 1.15 * s) * sin(a), side * 40 * q, ss(0.02, 0.2, q), 0.06 + 0.94 * s
	end
end
WORLDS.Cosmic = { sky = "sky_cosmic", still = 24, lit = { 178, 108, 220, 0.58 },
	back = {
		{ "galaxy", w = 1.85, x = 0.24, y = -0.2, a = 0.85, tint = 0.12, of = "Primary", move = function(t)
			return nil, nil, -t * 4, nil, 1 + 0.03 * wave(t, 17)
		end },
		{ "planet_rock", w = 0.6, a = 0.95, move = pass(0, 205, 34, 1) },
		{ "planet_ring", w = 0.95, a = 0.95, move = pass(0.36, -35, 34, 1) },
		{ "planet_sea", w = 0.66, a = 0.95, move = pass(0.7, 80, 34, 1) },
		{ "shard0", w = 0.055, c = { 226, 190, 255 }, tint = 0.3, of = "Accent", n = { 2, 3, 5 }, move = function(t, i) -- weightless
			return -0.42 + 0.84 * fr(i * 0.618), 0.32 + 0.11 * wave(t, 13 + 2 * i, rnd(i)) - 0.3 * rnd(i + 4), t * (6 + 3 * i)
		end },
		{ "shard1", w = 0.08, c = { 200, 170, 255 }, n = { 2, 3, 4 }, move = function(t, i)
			return -0.45 + 0.9 * fr(i * 0.618 + 0.4), 0.28 + 0.1 * wave(t, 15 + 2 * i, rnd(i + 2)) - 0.5 * rnd(i + 6), -t * (5 + 3 * i)
		end },
	},
	front = {},
}

WORLDS.Supreme = { sky = "sky_supreme", still = 0.6, lit = { 255, 255, 255, 0.85 },
	back = {
		{ "facets0", w = 1.75, a = 0.6, tint = 0.12, of = "Primary", move = function(t)
			return nil, nil, t * 3
		end },
		{ "facets0", w = 1.9, y = 1.12, a = 0.5, foot = true, move = function(t)
			return nil, nil, -t * 3
		end },
		{ "facets1", w = 1.12, a = 0.6, move = function(t)
			return nil, nil, -t * 4
		end },
		{ "prismbeam", w = 1.7, x = -0.56, y = -0.52, a = 0.85, pv = { 0.84, 0 }, move = function(t)
			return nil, nil, 44 + 14 * wave(t, 17)
		end },
		{ "prismbeam", w = 1.7, x = 0.56, y = -0.52, a = 0.85, flip = true, pv = { -0.84, 0 }, move = function(t)
			return nil, nil, -44 + 14 * wave(t, 21, 0.3)
		end },
		{ "glint", w = 0.24, a = 0.9, n = { 3, 5, 10 }, move = function(t, i)
			local p = 4 + 2 * rnd(i)
			local q, s = fr(t / p + rnd(i + 1)), floor(t / p + rnd(i + 1))
			return -0.45 + 0.9 * rnd(s * 3 + i), -0.4 + 0.9 * rnd(s * 5 + i), 45 * q, sin(q * pi), sin(q * pi)
		end },
	},
	front = {
		{ "crystal", w = 0.5, x = -0.42, y = 0.42, r = 38 }, -- grown out of the frame's sides
		{ "crystal", w = 0.44, x = 0.43, y = 0.42, r = -38, flip = true },
		{ "crystal", w = 0.4, x = 0.47, y = -0.32, r = -100, lv = 3 },
		{ "crystal", w = 0.34, x = -0.48, y = -0.04, r = 88, lv = 3, flip = true },
	},
}

local EYES = { { 0.32, -0.33 }, { -0.35, -0.3 }, { 0.36, 0.2 }, { -0.35, 0.22 } }
local function eye(p, k, w) -- opens slowly, looks about, blinks away; another place every time
	return { "eye", w = w, a = 0.85, tint = 0.35, of = "Accent", move = function(t)
		local q, s = fr(t / p + k), floor(t / p + k)
		local at = EYES[(s * 3 + floor(k * 7)) % 4 + 1]
		local d, f = q * p, 0
		if d < 0.5 then
			f = floor(d * 10)
		elseif d < 1.1 then
			f = 5
		elseif d < 1.7 then
			f = 6
		elseif d < 2.5 then
			f = 7
		elseif d < 2.58 or (d > 2.68 and d < 3.0) then
			f = 5
		elseif d < 2.68 then
			f = 1
		else
			f = max(0, 4 - floor((d - 3) * 14))
		end
		return at[1], at[2], 0, d < 3.4 and 1 or 0, nil, f
	end }
end
local function glitch(t) -- for an instant the picture slips
	local d = fr(t / 11) * 11
	return d < 0.05 and 0.035 or (d < 0.1 and -0.05 or (d > 0.22 and d < 0.27 and 0.02 or 0))
end
WORLDS.Secret = { sky = "sky_secret", still = 1.4, lit = { 26, 146, 138, 0.68 },
	back = {
		{ "lurker", w = 1.9, a = 0.85, move = function(t) -- something long slides by behind the pane
			local q = fr(t / 21)
			return -1.5 + 3 * q, 0.1 + 0.1 * sin(q * 7), 7 * cos(q * 7) , ends(q, 0.12)
		end },
		eye(7, 0.1, 0.42), eye(9, 0.6, 0.3),
		{ cover = "pane", a = 0.8, move = function(t)
			return glitch(t), 0
		end },
		{ cover = "pane", lv = 2, move = function(t) -- a second crack flashes up with the slip
			local g = glitch(t)
			return -3 * g, 0, 180, g ~= 0 and 0.5 or 0
		end },
	},
	front = {},
}

-- Ascended and Primordial (2026-12-25) stand on as few pictures as Secret: whole flocks of feathers and embers are one tile
local function open(late, side, lo, hi) -- a wing of light: it unfolds, holds its breath wide open and folds up slowly
	return function(t)
		local q = fr(t / 10 - late)
		local k = q < 0.24 and ss(0, 0.24, q) or 1 - ss(0.5, 1, q)
		return nil, nil, side * (lo + (hi - lo) * k), 0.72 + 0.28 * k, 0.9 + 0.1 * k
	end
end
WORLDS.Ascended = { sky = "sky_ascended", still = 3, lit = { 116, 172, 246, 0.55 },
	back = {
		{ "lightwing_low", w = 0.56, x = 0.1, y = 0.06, lv = 2, pv = { 0.22, 0.17 }, move = open(0.05, 1, -16, 6) },
		{ "lightwing_low", w = 0.56, x = -0.1, y = 0.06, lv = 2, flip = true, pv = { -0.22, 0.17 }, move = open(0.05, -1, -16, 6) },
		{ "lightwing", w = 0.78, x = 0.08, y = 0.05, pv = { 0.31, -0.23 }, move = open(0, 1, 20, -4) },
		{ "lightwing", w = 0.78, x = -0.08, y = 0.05, flip = true, pv = { -0.31, -0.23 }, move = open(0, -1, 20, -4) },
		{ tile = "rise", p = 1.1, move = function(t) -- the feathers go up
			return 0.03 * wave(t, 11), -t / 16
		end },
	},
	front = {},
}

local function heart(t) -- two beats, then a rest, 0 .. 1
	local u = fr(t / 5) * 5
	local a, b = u < 0.12 and u / 0.12 or math.exp((0.12 - u) * 5), u < 0.6 and 0 or u < 0.74 and (u - 0.6) / 0.14 or math.exp((0.74 - u) * 1.7)
	return max(0.7 * a, b)
end
local function creep(odd) -- the fire's way along the cracks is 8 pictures: two layers take turns, so it glides from one to the next
	return function(t)
		local k = fr(t / 9) * 8
		local n = odd and 2 * floor(k / 2) + 1 or 2 * floor((k + 1) / 2)
		return nil, nil, nil, 1 - abs(k - n), 1 + 0.02 * heart(t), n % 8
	end
end
WORLDS.Primordial = { sky = "sky_primordial", still = 0.74, lit = { 196, 58, 14, 0.62 },
	back = {
		{ "basalt", w = 2.3, move = function(t) -- the rock heaves with the beat
			return nil, nil, nil, nil, 1 + 0.02 * heart(t)
		end },
		{ "creep", w = 2.3, move = creep(false) },
		{ "creep", w = 2.3, lv = 2, move = creep(true) },
		{ "veins", w = 2.3, move = function(t) -- and every crack flares up with it
			return nil, nil, nil, heart(t), 1 + 0.02 * heart(t)
		end },
		{ tile = "cinder", p = 0.95, move = function(t)
			return 0.04 * wave(t, 7), -t / 9
		end },
	},
	front = {},
}
-- The rarities of event and limited pets (owner, 2026-12-29: "Make a seperate rating for event / limiteds thst dont have the same rarity as
-- other pets"; PetsConfig.EventRarities). From here to the end of the block, lowest first.
local FIREWORK = { { 255, 226, 110 }, { 120, 236, 255 }, { 255, 138, 206 }, { 160, 255, 150 }, { 255, 170, 96 } }
local function rocket(k) -- a burst of light: it opens fast, hangs and goes out; each time in another place
	return function(t, i)
		local u = t / 5.5 + k * 0.21 + i * 0.5
		local n, q = floor(u), fr(u)
		return -0.42 + 0.84 * rnd(n + k * 9 + i * 5), -0.5 + 0.5 * rnd(n + k * 4 + i * 3), 40 * rnd(n + k), (1 - ss(0.3, 0.85, q)) * ss(0, 0.04, q), 0.25 + 0.9 * (1 - (1 - min(1, q / 0.5)) ^ 3)
	end
end
local function confetti(k, dir) -- a snip of paper: it sinks, swings and turns over
	return function(t, i)
		i = i * 5 + k
		local q = fr(t / (9 + 5 * rnd(i)) + rnd(i + 2))
		return 1.1 * (rnd(i + 6) - 0.5) + 0.06 * sin(q * 14 + i), -0.72 + 1.6 * q, t * 40 * (dir or 1) + i * 70, nil, 0.7 + 0.6 * rnd(i + 4), floor(t * 6 + i * 3) % 8
	end
end
WORLDS.Festive = { sky = "sky_epic", still = 1.6, lit = { 255, 170, 150, 0.5 },
	back = {
		{ "glow", w = 2.6, y = 0.4, a = 0.9, c = { 255, 96, 110 } },
		{ "rays", w = 0.8, c = FIREWORK[1], n = 1, move = rocket(1) },
		{ "rays", w = 0.7, c = FIREWORK[2], n = { 1, 2, 2 }, move = rocket(2) },
		{ "rays", w = 0.86, c = FIREWORK[3], n = { 1, 1, 2 }, move = rocket(3) },
		{ "rays", w = 0.66, c = FIREWORK[4], lv = 2, move = rocket(4) },
		{ "glint", w = 0.34, c = FIREWORK[1], move = rocket(1) },
		{ "glint", w = 0.3, c = FIREWORK[2], n = { 1, 2, 2 }, move = rocket(2) },
		{ "glint", w = 0.36, c = FIREWORK[3], n = { 1, 1, 2 }, move = rocket(3) },
		{ strip = "bank_gold", p = 1.7, y = 0.3, h = 0.3, c = { 255, 150, 130 }, a = 0.9, move = function(t)
			return t / 60
		end },
		{ "petal", w = 0.1, c = FIREWORK[1], n = { 2, 3, 5 }, move = confetti(0) },
		{ "petal", w = 0.1, c = FIREWORK[2], n = { 2, 3, 5 }, move = confetti(1, -1) },
		{ "petal", w = 0.1, c = FIREWORK[3], n = { 1, 3, 5 }, move = confetti(2) },
		{ "petal", w = 0.1, c = FIREWORK[4], n = { 1, 2, 4 }, move = confetti(3, -1) },
		{ "cloud_big", w = 1.5, y = 0.62, c = { 255, 158, 140 }, move = function(t)
			return 0.03 * wave(t, 17)
		end },
		{ "cloud_big", w = 1.9, y = 0.92, c = { 226, 84, 112 }, foot = true, move = function(t)
			return -0.04 * wave(t, 21)
		end },
	},
	front = {},
}

local function spell(k, r, secs) -- sparks on a slow ring round the pet, one after another
	return function(t, i)
		local a = TAU * (t / secs + i / k)
		local up = 0.5 + 0.5 * sin(a)
		return r * cos(a), -0.02 + 0.34 * r * sin(a) - 0.1 * cos(a), nil, 0.35 + 0.65 * up, 0.5 + 0.6 * up
	end
end
WORLDS.Enchanted = { sky = "sky_supreme", still = 2.2, lit = { 255, 214, 250, 0.7 },
	back = {
		{ cover = "sky_supreme", c = { 232, 132, 246 } },
		{ "glow", w = 1.7, y = -0.1, c = { 150, 240, 255 }, move = function(t)
			return nil, nil, nil, 0.5 + 0.12 * wave(t, 6), 1 + 0.06 * wave(t, 6)
		end },
		{ "crystal", w = 0.86, x = -0.44, y = 0.24, r = -16, c = { 255, 190, 255 }, move = function(t)
			return nil, 0.24 + 0.012 * wave(t, 7), nil
		end },
		{ "crystal", w = 0.86, x = 0.46, y = 0.26, r = 15, flip = true, c = { 214, 200, 255 }, move = function(t)
			return nil, 0.26 + 0.012 * wave(t, 7, 0.4), nil
		end },
		{ "shard1", w = 0.13, c = { 255, 214, 255 }, n = { 2, 3, 4 }, move = function(t, i) -- splinters that float
			return -0.38 + 0.76 * fr(i * 0.618 + 0.1), -0.46 + 0.1 * (i % 3) + 0.03 * wave(t, 6 + i, i * 0.3), 14 * wave(t, 8 + i, i * 0.2) + i * 20
		end },
		{ "mote", w = 0.07, c = { 255, 226, 255 }, n = { 2, 4, 8 }, move = function(t, i)
			local q = fr(t / (10 + 5 * rnd(i)) + rnd(i + 2))
			return 0.96 * (rnd(i + 5) - 0.5) + 0.03 * wave(t, 4, rnd(i)), 0.6 - 1.2 * q, nil, ends(q, 0.2), 0.6 + 0.9 * rnd(i + 8)
		end },
		{ "glint", w = 0.13, c = { 255, 250, 210 }, n = { 5, 8, 11 }, move = function(t, i)
			return spell(11, 0.5, 16)(t, i)
		end },
		{ "crystal", w = 1.1, x = -0.3, y = 0.74, r = -5, foot = true, c = { 226, 150, 255 } },
		{ "crystal", w = 1.1, x = 0.4, y = 0.8, r = 6, flip = true, foot = true, c = { 190, 140, 250 } },
	},
	front = {},
}

WORLDS.Fabled = { sky = "sky_uncommon", still = 2, lit = { 214, 255, 170, 0.5 }, -- under the tree of the old tales, its crown full of golden lights
	back = {
		{ cover = "zone_sky_14", c = { 226, 255, 214 } },
		{ "glow", w = 1.5, y = -0.5, c = { 214, 255, 226 }, move = function(t)
			return nil, nil, nil, 0.4 + 0.1 * wave(t, 7)
		end },
		{ "glint", w = 0.09, c = { 255, 226, 96 }, n = { 4, 8, 14 }, move = function(t, i) -- the lights in the leaves
			local b = 0.5 + 0.5 * wave(t, 3 + 2 * rnd(i), rnd(i + 4))
			return 0.92 * (rnd(i + 1) - 0.5), -0.44 + 0.4 * rnd(i + 7), nil, 0.15 + 0.85 * b * b, 0.6 + 0.8 * rnd(i + 2)
		end },
		{ "ember", w = 0.1, c = { 255, 255, 190 }, n = { 3, 5, 9 }, move = function(t, i) -- and those that have come down: they wander
			local s = t / (7 + 4 * rnd(i)) + i
			return 0.46 * sin(s * 1.7 + i * 2), 0.18 + 0.26 * sin(s * 2.3 + i), nil, 0.4 + 0.6 * (0.5 + 0.5 * wave(t, 2.8, rnd(i + 3))), 0.5 + 0.5 * rnd(i + 6)
		end },
		{ "leaf1", w = 0.13, n = { 1, 2, 4 }, c = { 255, 240, 130 }, move = function(t, i)
			local q = fr(t / (13 + 4 * rnd(i)) + rnd(i + 1))
			return -0.4 + 0.8 * rnd(i + 5) + 0.12 * sin(q * 9 + i), -0.6 + 1.3 * q, 60 * sin(q * 8 + i), ends(q, 0.1), nil, floor(t * 4 + i * 3) % 8
		end },
		{ "cloud_big", w = 1.7, y = 0.86, c = { 60, 176, 110 }, foot = true, move = function(t)
			return 0.03 * wave(t, 19)
		end },
	},
	front = {},
}

WORLDS.Majestic = { sky = "sky_rare", still = 1, lit = { 190, 214, 255, 0.45 }, -- the hall of the stars, its wheel behind the pet like a crown
	back = {
		{ cover = "zone_sky_12", c = { 132, 150, 255 } },
		{ "rays", w = 2.1, y = -0.12, a = 0.65, c = { 255, 226, 150 }, move = function(t)
			return nil, nil, t * 5
		end },
		{ "rose", w = 1.12, y = -0.12, a = 0.5, c = { 255, 226, 150 }, move = function(t)
			return nil, nil, -t * 4
		end },
		{ "haloring", w = 1.36, y = -0.12, c = { 255, 214, 110 }, move = function(t)
			return nil, nil, nil, 0.8 + 0.2 * wave(t, 5), 1 + 0.015 * wave(t, 5)
		end },
		{ "shoot", w = 0.5, c = { 255, 240, 200 }, n = { 1, 2, 2 }, r = 152, move = function(t, i) -- stars fall past it
			local q = fr(t / 7 + i * 0.5)
			local k = min(1, q * 4)
			return 0.7 - 1.3 * k + 0.3 * i, -0.62 + 0.66 * k, 0, ends(k, 0.25)
		end },
		{ "glint", w = 0.1, c = { 255, 244, 200 }, n = { 3, 6, 10 }, move = function(t, i)
			local b = 0.5 + 0.5 * wave(t, 3 + 2 * rnd(i), rnd(i + 4))
			return 0.98 * (rnd(i + 1) - 0.5), -0.6 + 1.1 * rnd(i + 7), nil, b * b, 0.6 + 0.8 * rnd(i + 2)
		end },
		{ "cloud_big", w = 1.7, y = 0.88, c = { 96, 112, 240 }, foot = true, move = function(t)
			return 0.03 * wave(t, 19)
		end },
	},
	front = {},
}

local function curtain(y, secs, from, sway_) -- a veil of northern light that draws across and swells
	return function(t, i)
		return 1.7 * (0.5 - fr(t / secs + from + i / 2)) * 2, y + sway_ * wave(t, 9, from), nil, 0.76 + 0.24 * wave(t, 6 + 3 * from, from) -- both copies alike, or one sees where they meet
	end
end
WORLDS.Timeless = { sky = "sky_celestial", still = 3, lit = { 150, 255, 220, 0.42 }, -- a night without an end: the northern lights over still ice, which holds them too
	back = {
		{ tile = "stars", p = 0.9, move = function(t)
			return t / 300, 0
		end },
		{ "aurora1", w = 1.7, n = 2, a = 0.95, c = { 255, 150, 255 }, move = curtain(-0.42, 80, 0.3, 0.02) },
		{ "aurora0", w = 1.7, n = 2, c = { 170, 255, 190 }, move = curtain(-0.2, 58, 0, 0.03) },
		{ "aurora1", w = 1.7, n = 2, lv = 2, a = 0.8, c = { 170, 214, 255 }, move = curtain(-0.02, 44, 0.6, 0.025) },
		{ strip = "bank_night", p = 1.5, y = 0.24, h = 0.22, c = { 170, 230, 255 }, move = function(t)
			return t / 90
		end },
		{ "shoot", w = 0.6, r = 160, move = function(t)
			local q = min(1, fr(t / 9) * 7)
			return 0.7 - 1.5 * q, -0.6 + 0.5 * q, 0, ends(q, 0.25)
		end },
		{ fill = { 40, 92, 132 }, mid = { 34, 66, 120 }, to = { 12, 16, 60 }, y = 0.42 },
		{ "aurora0", w = 1.7, n = 2, r = 180, a = 0.5, foot = true, c = { 170, 255, 200 }, move = curtain(0.66, 58, 0, 0.012) },
		{ "ripple", w = 1.1, y = 0.5, c = { 190, 255, 236 }, n = 2, move = function(t, i)
			local q = fr(t / 7 + i / 2)
			return nil, nil, nil, ends(q, 0.3) * 0.7, 0.4 + 0.8 * q
		end },
	},
	front = {},
}

local function gate(t) -- the halo over the gate breathes
	return nil, nil, nil, 0.86 + 0.14 * wave(t, 5), 1 + 0.02 * wave(t, 5)
end
WORLDS.Angelic = { sky = "sky_breeze", still = 1.2, lit = { 255, 250, 224, 0.55 }, -- the gate of heaven: a golden halo in the sun over a sea of clouds
	back = {
		{ "glow", w = 1.5, y = -0.36, c = { 255, 246, 206 } },
		{ "rays", w = 3, y = -0.36, c = { 255, 246, 200 }, move = function(t)
			return nil, nil, t * 4
		end },
		{ "rays", w = 2.2, y = -0.36, c = { 255, 255, 255 }, a = 0.7, move = function(t)
			return nil, nil, -t * 3
		end },
		{ "cloud_mid", w = 1.0, n = 2, a = 0.9, c = { 255, 246, 226 }, move = function(t, i)
			return -1.1 + 2.2 * fr(t / 70 + i / 2), -0.02 + 0.14 * (i % 2)
		end },
		{ "haloring", w = 1.16, y = -0.08, c = { 255, 196, 48 }, move = gate },
		{ "haloring", w = 1.12, y = -0.08, c = { 255, 184, 30 }, move = gate },
		{ "haloring", w = 1.08, y = -0.08, c = { 255, 206, 70 }, move = gate },
		{ "haloring", w = 1.04, y = -0.08, c = { 255, 250, 206 }, lv = 2, move = gate },
		{ "column", w = 0.36, x = -0.42, y = 0.16, c = { 255, 250, 236 } },
		{ "column", w = 0.36, x = 0.42, y = 0.16, flip = true, c = { 255, 250, 236 } },
		{ "feather", w = 0.24, n = { 2, 3, 5 }, move = down(1) },
		{ "glint", w = 0.12, c = { 255, 232, 130 }, n = { 3, 5, 9 }, move = function(t, i)
			local b = 0.5 + 0.5 * wave(t, 2.6 + 2 * rnd(i), rnd(i + 4))
			return 0.96 * (rnd(i + 1) - 0.5), -0.62 + 1.0 * rnd(i + 7), nil, b * b, 0.6 + 0.8 * rnd(i + 2)
		end },
		{ "cloud_big", w = 1.35, x = -0.3, y = 0.56, move = function(t)
			return -0.3 + 0.025 * wave(t, 15), nil
		end },
		{ "cloud_big", w = 1.35, x = 0.42, y = 0.66, c = { 255, 246, 224 }, flip = true, move = function(t)
			return 0.42 + 0.025 * wave(t, 18, 0.3), nil
		end },
		{ "cloud_big", w = 2, y = 0.94, foot = true, c = { 226, 240, 255 }, move = function(t)
			return 0.03 * wave(t, 21, 0.6)
		end },
	},
	front = {},
}
--[[/worlds]]

-------------------------------------------------------------------------------------------------------- the light on the bezel
-- From Legendary up a light runs on the bezel of a tile (o.Edge), where no pet hides it, and how it runs is the tier's own.
-- { its colour, function(t) -> where it stands (degrees from the top, clockwise), how strong it is (0 .. 1), two = two of them }
local RIM = PetsConfig.Likened({
	Legendary = { { 255, 251, 210 }, function(t) -- the sun goes round
		return t * 46, 0.95
	end },
	Mythic = { { 255, 182, 60 }, function(t) -- fire licks up from below
		return 180 + 46 * wave(t, 9), 0.75 + 0.2 * wave(t, 2.6)
	end },
	Sacred = { { 255, 255, 255 }, function(t) -- a bell swings and comes to rest
		local u = fr(t / 6.2) * 6.2
		return 66 * sin(u * TAU / 1.9) * math.exp(-u * 0.33), 0.95
	end },
	Divine = { { 255, 246, 178 }, function(t) -- the chariot's wheel
		return t * 60, 0.95
	end },
	Celestial = { { 214, 232, 255 }, function(t) -- the moon rises at the left and sets at the right
		local q = fr(t / 6.5)
		return -125 + 250 * q, ends(q, 0.16)
	end },
	Eternal = { { 255, 224, 124 }, function(t) -- a second hand
		return 30 * tick(t, 3), 1
	end },
	Cosmic = { { 255, 214, 255 }, function(t) -- two stars round each other, now fast, now slow
		return t * 64 + 24 * wave(t, 2.8), 0.95
	end, two = true },
	Supreme = { { 255, 255, 255 }, function(t) -- a cut stone turned in the light
		return t * 40, 0.95
	end, two = true },
	Secret = { { 160, 255, 246 }, function(t) -- it strikes somewhere and dies away
		return 360 * rnd(floor(t / 4)), 1 - fr(t / 4) * 1.3
	end },
	Ascended = { { 255, 255, 255 }, function(t) -- it climbs from the foot to the top, left and right by turns
		local q = fr(t / 3.2)
		return 180 + (floor(t / 3.2) % 2 == 0 and 180 or -180) * ss(0, 1, q), ends(q, 0.14)
	end },
	Primordial = { { 255, 122, 24 }, function(t) -- two fires eat their way round, now fast, now slow, and flare with the heart
		return t * 30 + 26 * wave(t, 3.7), 0.6 + 0.4 * heart(t)
	end, two = true },
})
local function seq(k) -- { place, transparency, ... }
	local q = {}
	for i = 1, #k, 2 do
		table.insert(q, NumberSequenceKeypoint.new(k[i], k[i + 1]))
	end
	return NumberSequence.new(q)
end
local ONE, TWO = seq({ 0, 0, 0.16, 0.2, 0.42, 1, 1, 1 }), seq({ 0, 0, 0.12, 0.25, 0.3, 1, 0.7, 1, 0.88, 0.25, 1, 0 })

local function bezelLine(m, parent, z)
	local f = UITheme.frame(parent, { Name = "TierRim", Transparency = 1, ZIndex = z })
	f:SetAttribute("Decor", true)
	UITheme.corner(f, m.Corner)
	local line, grad = UITheme.stroke(f, 0.06, nil, Enum.ApplyStrokeMode.Border), Instance.new("UIGradient")
	grad.Parent = line
	return { Frame = f, Line = line, Grad = grad }
end
local function rimLight(m, z)
	local def = RIM[m.Rarity]
	if m.Rim then
		m.Rim.Frame.Visible = def ~= nil
	end
	if not def then
		return nil
	end
	local face = m.Box.Parent
	m.Rim = m.Rim or bezelLine(m, face, m.Box.ZIndex)
	local a, b = m.Rim, nil
	if m.Over then -- the front layers' cover of the two lower corners lies over it, so it is drawn on that again
		local low = UITheme.frame(m.Over, { Name = "RimLow", Transparency = 1, Size = UDim2.fromScale(1, 0.5), Position = UDim2.fromScale(0.5, 0.75), ZIndex = z })
		low.ClipsDescendants = true
		b = bezelLine(m, low, z)
		b.Frame.Size, b.Frame.Position = UDim2.fromScale(1, 2), UDim2.fromScale(0.5, 0)
	end
	for _, l in { a, b } do
		l.Line.Thickness = math.clamp((face.Parent.AbsoluteSize.X - m.w) / 2 / math.min(m.w, m.h), 0.02, 0.12) -- as wide as the bezel
		l.Line.Color = Color3.fromRGB(def[1][1], def[1][2], def[1][3])
		l.Grad.Transparency = if def.two then TWO else ONE
	end
	local was, seen = 999, 999
	return function(t)
		local at, strong = def[2](t)
		at, strong = (at + 90) % 360, 1 - strong
		if abs(at - was) > 5 then -- a stroke's gradient costs as much as five other writes
			was, a.Grad.Rotation = at, at
			if b then
				b.Grad.Rotation = at
			end
		end
		if abs(strong - seen) > 0.08 or (strong == 1) ~= (seen == 1) then
			seen, a.Line.Transparency = strong, strong
			if b then
				b.Line.Transparency = strong
			end
		end
	end
end

-------------------------------------------------------------------------------------------------------- building
local TOUCH = UserInputService.TouchEnabled and not UserInputService.MouseEnabled
local RATE = if TOUCH then 20 else 40 -- how often a small tile moves in a second; a card moves every frame
local BUDGET = 0.00037 -- seconds of a frame: with more tiles on screen than it moves, each of them moves less often
local CAP = if TOUCH then 20 else 60 -- moving scenes at once; past it the commonest tiers hold still
local SLICE = 96 -- the corner's radius in the edge pictures, px
local WHITE = Color3.new(1, 1, 1)

local frames = {} -- art name (and flip) -> its flipbook rectangles, shared by every scene
local function rects(name, flip)
	local key = if flip then name .. "-" else name
	local f = frames[key]
	if not f then
		local a = TierArt[name]
		local x, y, w, h, across, high = a[2], a[3], a[4], a[5], a[6], a[7]
		-- a pixel less all round: scaled down, a picture's edge would show its neighbour's
		f = { Size = Vector2.new(if flip then 2 - w else w - 2, h - 2), Id = UITheme.image(a[1]) or "", Ratio = h / w }
		for i = 0, across * high - 1 do
			f[i] = Vector2.new(x + (i % across) * w + (if flip then w - 1 else 1), y + (i // across) * h + 1)
		end
		frames[key] = f
	end
	return f
end

local function rgb(c)
	return Color3.fromRGB(c[1], c[2], c[3])
end
-- the pet's hue at full brightness, mixed in: the pictures are multiplied by it, and a dark pet must not dim its world
local function tinted(c, share, pet)
	if not (share and pet) then
		return c
	end
	local h, s = pet:ToHSV()
	return c:Lerp(Color3.fromHSV(h, math.min(s, 0.85), 1), share)
end

local function image(parent, name, id, z, color)
	local im = Instance.new("ImageLabel")
	im.Name = name
	im.AnchorPoint = CENTER
	im.Position = UDim2.fromScale(0.5, 0.5)
	im.BackgroundTransparency = 1
	im.BorderSizePixel = 0
	im.Image = id
	im.ImageColor3 = color
	im.ZIndex = z
	im.Parent = parent
	return im
end

-- Each maker returns function(t), which moves its layer; m.ux, m.uy = one unit as a share of the frame, m.fx, m.fy = the
-- focus. A layer is written to only when it has moved FINE of a pixel since the last time: writing is what a scene costs.
local FINE = 0.5
local function sprite(m, parent, s, i, z, color)
	local name = s[1] or s.cover
	local f = rects(name, s.flip)
	local im = image(parent, name, f.Id, z, color)
	im.ImageRectSize, im.ImageRectOffset = f.Size, f[0]
	local ux, uy, fx, fy = m.ux, m.uy, m.fx, m.fy
	local w = s.w
	if s.cover then
		w = if s.spin then math.sqrt(1 / (ux * ux) + 1 / (uy * uy)) / math.min(1, f.Ratio) else math.max(1 / ux, 1 / uy / f.Ratio) * 1.02
		fx, fy = 0.5, 0.5 + (0.5 - (s.at or 0.5)) * (w * f.Ratio * uy - 1)
		m.Paint = { w * ux, w * uy, fx - w * ux / 2, fy - w * f.Ratio * uy / 2 }
	elseif s.on then
		ux, uy, fx, fy = table.unpack(m.Paint)
	end
	local sw, sh = w * ux, w * f.Ratio * uy
	local x0, y0, r0, alpha = s.x or 0, s.y or 0, s.r or 0, s.a or 1
	local px, py = if s.pv then s.pv[1] else 0, if s.pv then s.pv[2] else 0
	local pivot, move = s.pv ~= nil, s.move
	local lr, la, lk, lf, lx, ly = 0, 1, 1, 0, 9, 9
	local side = max(4, sw * m.w, sh * m.h) -- its longer side, px
	local ex, ey, er, ek = FINE / m.w, FINE / m.h, math.deg(2 * FINE / side), 2 * FINE / side
	im.Size, im.ImageTransparency = UDim2.fromScale(sw, sh), 1 - alpha
	return function(t)
		local x, y, r, a, k, n
		if move then
			x, y, r, a, k, n = move(t, i)
		end
		if a and (abs(a - la) > 0.02 or (a < 0.01) ~= (la == 0)) then
			if a < 0.01 then
				la = 0
				im.Visible = false
				return
			elseif la == 0 then
				im.Visible = true
			end
			la = a
			im.ImageTransparency = 1 - a * alpha
		elseif la == 0 then
			return
		end
		local turn = if r then r + r0 else r0
		if abs(turn - lr) > er then
			lr = turn
			im.Rotation = turn
		end
		if x or y or pivot then
			x, y = x or x0, y or y0
			if pivot then
				local q = math.rad(turn)
				local c, d = math.cos(q), math.sin(q)
				x, y = x + px * c - py * d, y + px * d + py * c
			end
			x, y = fx + x * ux, fy + y * uy
			if abs(x - lx) > ex or abs(y - ly) > ey then
				lx, ly = x, y
				im.Position = UDim2.fromScale(x, y)
			end
		end
		if k and abs(k - lk) > ek then
			lk = k
			im.Size = UDim2.fromScale(sw * k, sh * k)
		end
		if n and n ~= lf then
			lf = n
			im.ImageRectOffset = f[n] or f[0]
		end
	end, function()
		im.Position = UDim2.fromScale(fx + x0 * ux, fy + y0 * uy)
		im.Rotation = r0
	end
end

-- the picture holds two repeats across; the label stands still and shows at most one, slid through the picture, so it
-- moves in parts of a pixel and its foot stays on the frame's
local function strip(m, parent, s, z, color)
	local a, f = TierArt[s.strip], rects(s.strip)
	local im = image(parent, s.strip, f.Id, z, color)
	local w = 1 / m.ux
	local px = 512 / math.max(s.p, w) -- picture px in a unit
	local bob = s.bob or 0
	local top, foot = s.y, (1 - m.fy) / m.uy
	local full = if s.h then s.h else a[5] / px - 2 * bob
	local h = math.min(foot - top, full)
	local py = if s.h then a[5] / s.h else px
	im.Size = UDim2.fromScale(1, h * m.uy)
	im.Position = UDim2.fromScale(0.5, m.fy + (top + h / 2) * m.uy)
	im.ImageRectSize = Vector2.new(w * px, h * py)
	im.ImageTransparency = 1 - (s.a or 1)
	local x0, y0, move = a[2], a[3] + bob * py, s.move
	local e, lx, ly = FINE * px / (m.ux * m.w), 9e9, 0
	return function(t)
		local u, d = move(t)
		local x, y = x0 + (u % 1) * 512, y0 + (if d then d * py else 0)
		if abs(x - lx) > e or abs(y - ly) > e then
			lx, ly = x, y
			im.ImageRectOffset = Vector2.new(x, y)
		end
	end
end
local function sand(m, parent, s, z, color)
	local a, f = TierArt[s.sand], rects(s.sand)
	local im = image(parent, s.sand, f.Id, z, color)
	local h = 1 / m.uy
	local px = 512 / math.max(s.p, h)
	im.Size = UDim2.fromScale(s.w * m.ux, 1)
	im.Position = UDim2.fromScale(if s.edge < 0 then s.w * m.ux / 2 else 1 - s.w * m.ux / 2, 0.5)
	im.ImageRectSize = Vector2.new(a[4], h * px)
	im.ImageTransparency = 1 - (s.a or 1)
	local x0, y0, move = a[2], a[3], s.move
	return function(t)
		im.ImageRectOffset = Vector2.new(x0, y0 + (move(t) % 1) * 512)
	end
end
local function tile(m, parent, s, z, color)
	local im = image(parent, s.tile, rects(s.tile).Id, z, color)
	local px, py = s.p * m.ux, s.p * m.uy -- one repeat as a share of the frame
	im.ScaleType = Enum.ScaleType.Tile
	im.Size = UDim2.fromScale(1 + px, 1 + py)
	im.TileSize = UDim2.fromScale(px / (1 + px), py / (1 + py))
	im.ImageTransparency = 1 - (s.a or 1)
	local move = s.move
	return function(t)
		local u, v = move(t)
		im.Position = UDim2.fromScale(0.5 - px / 2 + (u % 1) * px, 0.5 - py / 2 + (v % 1) * py)
	end
end

local function pan(m, parent, s, z, color)
	local a, f = TierArt[s.pan], rects(s.pan)
	local im = image(parent, s.pan, f.Id, z, color)
	im.Size = UDim2.fromScale(1, 1)
	UITheme.corner(im, m.Corner)
	local h = math.min(a[5] - 2, (a[4] - 2) * m.h / m.w)
	local w = h * m.w / m.h
	im.ImageRectSize = Vector2.new(w, h)
	local x0, y0, rx, ry, move = a[2] + 1, a[3] + 1, a[4] - 2 - w, a[5] - 2 - h, s.move
	return function(t)
		local u, v = move(t)
		im.ImageRectOffset = Vector2.new(x0 + u * rx, y0 + (v or 0.5) * ry)
	end
end

local function layer(m, parent, s, i, z)
	if s.fill then
		local y = m.fy + s.y * m.uy
		if y < 0.98 then
			local g = UITheme.frame(parent, { Name = "Ground", Color = WHITE, Size = UDim2.fromScale(1, 1 - y), Position = UDim2.fromScale(0.5, (1 + y) / 2), ZIndex = z })
			local shade = UITheme.gradient(g, { rgb(s.fill), rgb(s.to) }, 90)
			if s.mid then
				shade.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, rgb(s.fill)), ColorSequenceKeypoint.new(0.3, rgb(s.mid)), ColorSequenceKeypoint.new(1, rgb(s.to)) })
			end
			shade.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.14, 0), NumberSequenceKeypoint.new(1, 0) }) -- no hard horizon
		end
		return nil
	end
	local color = tinted(if s.c then rgb(s.c) else WHITE, s.tint, m.Colors and m.Colors[s.of or "Primary"])
	if s.strip then
		return strip(m, parent, s, z, color)
	elseif s.sand then
		return sand(m, parent, s, z, color)
	elseif s.tile then
		return tile(m, parent, s, z, color)
	elseif s.pan then
		return pan(m, parent, s, z, color)
	end
	local step, place = sprite(m, parent, s, i, z, color)
	place()
	return if s.move or s.pv then step else nil
end

-- the frame is a rounded box and a Frame cuts its children square, so a picture of the four corners in the tile's bezel
-- colours lies over the back layers, and one of the two lower corners over the front ones
local function corner(m, parent, name, z)
	local f = rects(name)
	local im = image(parent, "Edge", f.Id, z, WHITE)
	im.ImageRectSize, im.ImageRectOffset = f.Size, f[0]
	im.ScaleType = Enum.ScaleType.Slice
	im.SliceCenter = Rect.new(SLICE, SLICE, 256 - SLICE, 256 - SLICE)
	im.SliceScale = m.Corner * math.min(m.w, m.h) / SLICE
	im.Size = UDim2.fromScale(1, 1)
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Color = m.Edge.Color
	g.Parent = im
	if m.Line and parent == (m.Over or m.Box) then -- the tile's own thin light, which the cover took at the corners
		local cap = UITheme.frame(parent, { Name = "EdgeLight", Transparency = 1, ZIndex = z })
		UITheme.corner(cap, m.Corner)
		local l = m.Line:Clone()
		l.Parent = cap
		if m.Follow then
			m.Follow:Disconnect()
		end
		m.Follow = m.Line:GetPropertyChangedSignal("Color"):Connect(function() -- a modifier colours it, Rainbow all the time
			l.Color, l.Transparency = m.Line.Color, m.Line.Transparency
		end)
	end
end

local function sky(m, z)
	local f = rects(WORLDS[m.Rarity].sky)
	local im = image(m.Box, "Sky", f.Id, z, tinted(WHITE, if m.Colors then 0.16 else nil, m.Colors and m.Colors.Primary))
	im.ImageRectSize, im.ImageRectOffset = f.Size, f[0]
	im.Size = UDim2.fromScale(1, 1)
	return im
end

local function holder(m, parent, name, z)
	local f
	if m.Group then
		f = Instance.new("CanvasGroup")
		f.AnchorPoint, f.Position, f.Size, f.BackgroundTransparency, f.ZIndex = CENTER, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1), 1, z
	else
		f = UITheme.frame(parent, { Name = name, Transparency = 1, ZIndex = z })
	end
	f.Name = name
	f.ClipsDescendants = true
	f:SetAttribute("Decor", true) -- scenery: the layout checks skip it
	f.Parent = parent
	return f
end

local function build(m)
	local W = WORLDS[m.Rarity]
	local s = m.Box.AbsoluteSize
	m.w, m.h = s.X, s.Y
	local U = (if s.X > s.Y then math.max(s.Y, s.X * 0.8) else s.X) * m.Scale
	m.ux, m.uy = U / s.X, U / s.Y
	local level = m.Level or (if U < 170 then 1 elseif U < 330 then 2 else 3)
	if TOUCH and not m.Level then
		level -= 1 -- 0: a small tile of a phone, half the copies of level 1
	end
	m.Detail = level
	for _, c in m.Box:GetChildren() do
		if c ~= m.Still then
			c:Destroy()
		end
	end
	if m.Front then
		m.Over = m.Over or holder(m, m.Front, "TierFront", m.FrontZ) -- only now: a waiting tile is as few pieces as can be
		m.Over:ClearAllChildren()
		local p, a, b = m.Over.Parent, m.Box.AbsolutePosition, nil
		b = p.AbsoluteSize
		m.Over.Size = UDim2.fromScale(s.X / b.X, s.Y / b.Y)
		m.Over.Position = UDim2.fromScale((a.X + s.X / 2 - p.AbsolutePosition.X) / b.X, (a.Y + s.Y / 2 - p.AbsolutePosition.Y) / b.Y)
	end
	for _, f in { m.Box, m.Over } do
		if m.Group then
			UITheme.corner(f, m.Corner)
		end
	end
	local steps, z, tall = {}, 1, (1 - m.fy) / m.uy > 0.75
	if W.sky then
		sky(m, z)
	end
	local stage = m.Box
	if W.cam then
		stage = UITheme.frame(m.Box, { Name = "Stage", Transparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = z })
		table.insert(steps, function(t)
			local x, y, k = W.cam(t)
			stage.Position, stage.Size = UDim2.fromScale(0.5 + x, 0.5 + y), UDim2.fromScale(k, k)
		end)
	end
	local function add(list, parent)
		for _, l in list do
			if math.max(level, 1) >= (l.lv or 1) and (tall or not l.foot) then
				z += 1
				local n = l.n
				for i = 0, (if type(n) == "table" then n[level] or math.max(1, n[1] // 2) else n or 1) - 1 do
					local step = layer(m, parent, l, i, z)
					if step then
						table.insert(steps, step)
					end
				end
			end
		end
	end
	add(W.back, stage)
	local lit = W.lit
	if lit[4] > 0 then -- the light the pet stands in, half its own colour from Legendary up
		z += 1
		local g = image(m.Box, "Lit", rects("glow").Id, z, tinted(rgb(lit), if m.Colors then 0.5 else nil, m.Colors and m.Colors.Accent))
		g.ImageRectSize, g.ImageRectOffset = rects("glow").Size, rects("glow")[0]
		g.Size = UDim2.fromScale(1.25 * m.ux, 1.25 * m.uy)
		g.Position = UDim2.fromScale(m.fx, m.fy + 0.05 * m.uy)
		g.ImageTransparency = 1 - lit[4]
	end
	if m.Edge then
		corner(m, m.Box, "edge", z + 1)
	end
	if m.Over then
		add(W.front, m.Over)
		if m.Edge then
			corner(m, m.Over, "edge_low", z + 1)
		end
	end
	local light = m.Edge and rimLight(m, z + 1)
	if light then
		table.insert(steps, light)
	end
	m.Steps, m.Built = steps, true
end

-------------------------------------------------------------------------------------------------------- the one clock
local scenes, moving, still = {}, { Card = {}, Tile = {} }, false
local conn, look, turn, debt, cost, note, rate = nil, 0, 0, 0, 0, "", 0
local beat, since, busy, looking = 0, 0, false, 0
local STAY = 0.15 -- s in view before a waiting tile's layers are built: one that flies past stays a picture
local CALM = 0.08 -- s a card has to keep its size before its layers are built: it unfolds with a spring that stands still for a moment at its widest

-- on screen: every parent visible, its ScreenGui on, inside the viewport and inside every parent that clips it
local function onScreen(m)
	local box = m.Box
	if m.Paused or not m.Rarity then
		return false
	end
	if not m.Chain then
		m.Gui = box:FindFirstAncestorWhichIsA("LayerCollector")
		if not m.Gui then
			return false
		end
		m.Chain, m.Clips = {}, {}
		local a = box.Parent
		while a and a ~= m.Gui do
			if a:IsA("GuiObject") then
				table.insert(m.Chain, a)
				if a.ClipsDescendants then
					table.insert(m.Clips, a)
				end
			end
			a = a.Parent
		end
	end
	if m.Gui:IsA("ScreenGui") and not m.Gui.Enabled then
		return false
	end
	for _, a in m.Chain do
		if not a.Visible then
			return false
		end
	end
	local p, s = box.AbsolutePosition, box.AbsoluteSize
	if s.X < 8 or s.Y < 8 then
		return false
	end
	if m.Gui:IsA("ScreenGui") then
		local v = workspace.CurrentCamera.ViewportSize
		if p.X > v.X or p.Y > v.Y or p.X + s.X < 0 or p.Y + s.Y < -80 then
			return false
		end
	end
	for _, c in m.Clips do
		local cp, cs = c.AbsolutePosition, c.AbsoluteSize
		if p.X > cp.X + cs.X or p.Y > cp.Y + cs.Y or p.X + s.X < cp.X or p.Y + s.Y < cp.Y then
			return false
		end
	end
	return true
end

-- the layers stand: the still picture over them goes
local function unveil(m)
	local im, how = m.Still, TweenInfo.new(0.45, Enum.EasingStyle.Sine)
	m.Still = nil
	if still then
		im:Destroy()
		return
	end
	if m.Group and m.Over then
		m.Over.GroupTransparency = 1
		TweenService:Create(m.Over, how, { GroupTransparency = 0 }):Play()
	end
	local tw = TweenService:Create(im, how, { ImageTransparency = 1 })
	tw.Completed:Once(function()
		im:Destroy()
	end)
	tw:Play()
end

local function step(m, t)
	for _, f in m.Steps do
		f(t)
	end
end

local function sortMoving()
	table.clear(moving.Card)
	table.clear(moving.Tile)
	local on = {}
	for _, m in scenes do
		if m.On and m.Built then
			table.insert(on, m)
		end
	end
	if #on > CAP then
		table.sort(on, function(a, b)
			return a.Tier > b.Tier
		end)
	end
	for i = 1, math.min(#on, CAP) do
		table.insert(if on[i].Detail == 3 then moving.Card else moving.Tile, on[i])
	end
end

local spent = 0 -- s of this frame on building alone: while a window pops in, the first look at it costs more than the budget every frame
local first = nil -- the card or window whose world was set last: looked at every frame until it stands
local function near(a, b) -- the same size, but for a spring's last tremble
	return b ~= nil and math.abs(a.X - b.X) < 0.02 * a.X and math.abs(a.Y - b.Y) < 0.02 * a.Y
end
-- one look: is it on screen, does it have to be built. True when what moves has changed
local function see(m, t)
	local on, changed = onScreen(m), false
	if on then
		local s = m.Box.AbsoluteSize
		if m.Built and (math.abs(s.X / s.Y - m.w / m.h) > 0.02 * m.w / m.h or math.abs(math.log(s.X / m.w)) > 0.25) then
			m.Built = false -- another shape (a rotated phone) or size (a pet put in its pen gets a big tile): places, corners and detail are the old one's
		end
		m.Since = m.Since or t
		if not near(s, m.Was) then
			m.Was, m.Calm = s, t
		end
		-- a still picture stands there meanwhile: a tile waits for its time, a card that unfolds for its full size
		local wait = m.Still and t < math.max(m.Calm + CALM, if m.After then math.max(m.After, m.Since + STAY) else 0)
		if not m.Built and not wait then
			busy = true
			if spent < (if m.After and m.Still then 1e-6 else 0.0015) then -- one waiting tile a frame: the engine needs as long again to take its pieces in
				local from = os.clock()
				build(m)
				step(m, if still then WORLDS[m.Rarity].still else t + m.Phase)
				if m.Still then
					unveil(m)
				end
				spent += os.clock() - from
				changed = true
			end
		end
	end
	if on ~= m.On then
		m.On = on
		changed = true
	end
	return changed
end

local QA = if RunService:IsStudio() then Players.LocalPlayer else nil
local function drive(dt)
	local t = os.clock()
	still = UITheme.Motion ~= nil and UITheme.Motion.reduced
	local low = UITheme.Motion ~= nil and UITheme.Motion.low
	-- Each scene is looked at about eight times a second. The first question where a frame is on screen makes the engine lay
	-- out all that moved since, so it is asked in one frame of four, except while new tiles wait to be built.
	local changed = false
	beat, since = (beat + 1) % 4, since + dt
	local n = if beat == 0 or busy then math.min(#scenes, math.ceil(#scenes * since * 8)) else 0
	if n > 0 then
		since, busy = 0, false
	end
	spent = 0
	if first and (first.Dead or first.Built or not first.Box.Parent) then
		first = nil
	elseif first then
		changed = see(first, t)
	end
	for _ = 1, n do
		look = look % #scenes + 1
		local m = scenes[look]
		if m.Dead or not m.Box.Parent then
			table.remove(scenes, look)
			changed = true
			look -= 1
			if #scenes == 0 then
				break
			end
		else
			changed = see(m, t) or changed
		end
	end
	if changed then
		sortMoving()
	end
	looking += (os.clock() - t - looking) * 0.05
	if #scenes == 0 then
		conn:Disconnect()
		conn = nil
		return
	end
	local cards, tiles = moving.Card, moving.Tile
	if not still then
		for _, m in cards do
			if m.Built and not (low and beat % 2 == 1) then
				step(m, t + m.Phase)
			end
		end
		local count = #tiles
		debt = math.min(debt + count * (if low then RATE / 2 else RATE) * dt, count)
		local owed, stop = debt, math.max(t + BUDGET, os.clock() + BUDGET / 3)
		while debt >= 1 and os.clock() < stop do
			debt -= 1
			turn = turn % count + 1
			if tiles[turn].Built then
				step(tiles[turn], t + tiles[turn].Phase)
			end
		end
		rate += ((owed - debt) / math.max(count, 1) / math.max(dt, 0.001) - rate) * 0.05
	end
	if QA and #cards + #tiles > 0 then -- tools/tier_shots.py reads them: scenes mounted / cards moving / tiles moving, and the cost of a frame
		cost = cost * 0.95 + (os.clock() - t) * 0.05
		local now = string.format("%d/%d/%d", #scenes, #cards, #tiles)
		if now ~= note then
			note = now
			QA:SetAttribute("QATierScenes", now)
		end
		QA:SetAttribute("QATierCostUs", math.floor(cost * 1e6 + 0.5))
		QA:SetAttribute("QATierHz", string.format("%.0f, look %.0fus", rate, looking * 1e6)) -- how often each tile moved in the last second, and the share of the cost that finds out what is on screen
	end
end

-------------------------------------------------------------------------------------------------------- the module
local function tierOf(rarity)
	local def = PetsConfig.Rarities[rarity]
	return if def then def.Tier else 0
end

function TierScene.Mount(frame, rarity, o)
	o = o or {}
	local m = { Group = o.Group == true, Corner = o.Corner or 0.16, Edge = o.Edge, Scale = o.Scale or 1, Level = o.Level,
		Line = o.Edge and frame:FindFirstChildOfClass("UIStroke"), Phase = o.Phase or math.random() * 40, After = o.After, Paused = false, On = false, Built = false, Steps = {}, Tier = 0,
		Front = o.Front, FrontZ = o.FrontZIndex or (o.Front and o.Front.ZIndex) } -- the front layers' frame (m.Over) comes with them
	local focus = o.Focus or Vector2.new(0.5, 0.45)
	m.fx, m.fy = focus.X, focus.Y
	m.Box = holder(m, frame, "TierScene", o.ZIndex or frame.ZIndex)
	m.Frame = m.Box
	function m.Set(r, species)
		r = if WORLDS[r] then r else nil
		local tier = r and WORLDS[r].rank or tierOf(r)
		local def = if tier >= 5 and species then PetsConfig.Get(species) else nil
		species = if def then species else nil -- below Legendary every pet of a tier has the same world
		if r == m.Rarity and species == m.Species then
			return
		end
		m.Rarity, m.Species, m.Tier, m.Colors, m.Built = r, species, tier, if def then def.Colors else nil, false
		if m.Still then
			m.Still:Destroy()
			m.Still = nil
		end
		if r and WORLDS[r].sky and (m.After and not m.Since or m.Group and m.Level ~= 3) then -- a card too: its sky is there at once, the rest blooms in
			m.Still = sky(m, 99)
			UITheme.corner(m.Still, m.Corner)
		end
		first = if m.Group and r and o.First ~= false then m else first
		if not r then
			m.Box:ClearAllChildren()
			if m.Over then
				m.Over:ClearAllChildren()
			end
			if m.Rim then
				m.Rim.Frame.Visible = false
			end
		end
	end
	function m.Pause()
		m.Paused = true
	end
	function m.Play()
		m.Paused = false
	end
	function m.Destroy()
		m.Dead = true
		if m.Follow then
			m.Follow:Disconnect()
		end
		for _, f in { m.Box, m.Over or m.Box, if m.Rim then m.Rim.Frame else m.Box } do
			f:Destroy()
		end
	end
	m.Set(rarity, o.Species)
	table.insert(scenes, if m.Level == 3 or m.Group then math.min(look, #scenes) + 1 else #scenes + 1, m) -- a window's or a card's world is looked at next, the tiles in turn
	busy = busy or not m.Still
	if not conn then
		conn = RunService.RenderStepped:Connect(UITheme.wrap("TierScene", drive))
	end
	return m
end

-- a tilted card (Kit.card3D) whose face a world fills: the light line inside its outline goes over the world, which would
-- cover all of it but a row of dashes, and its shading goes, for the world has its own light
function TierScene.Card(face)
	local cap = UITheme.frame(face, { Name = "Bevel", Transparency = 1, ZIndex = 90 })
	UITheme.corner(cap, 0.05)
	face.OutlineLight.Parent = cap
	face.Parent.Shade.Visible = false
end

-- WindowScene adds the windows' worlds here and draws them with the same helpers
TierScene.Worlds = WORLDS
TierScene.Math = { fr = fr, rnd = rnd, wave = wave, ends = ends, flash = flash }

-- how large a pet stands in front of its world, against the size it has without one: the world must show on both sides of
-- it. From Legendary up it is larger again and breaks out of its frame a little
function TierScene.Pop(rarity)
	local t = tierOf(rarity)
	return if t < 5 then 0.8 else 0.88 + 0.008 * (t - 5)
end

return TierScene
