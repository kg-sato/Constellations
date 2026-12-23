--!nocheck
-- Figures (owner, 2026-12-22: "I liked the feather made into wings creative look for our gamepasses, can you remake or add
-- some of the other backgrounds in different parts of the Ui to have that type of creativity? Not just feathers but the
-- idea / concept of having a fun background"): behind the picture of a card stands a figure built out of many of one small
-- thing that belongs to it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local TierArt = require(script.Parent:WaitForChild("TierArt"))
local TierScene = require(script.Parent:WaitForChild("TierScene"))

local Figures = {}

--[[bits]]
local BITS = {
	arc = { "fig_bits", 734, 4, 74, 170, 1, 1 },
	balloon = { "fig_bits", 370, 208, 110, 140, 1, 1 },
	blade = { "fig_bits", 452, 4, 100, 190, 1, 1 },
	bolt = { "fig_bits", 226, 4, 110, 200, 1, 1 },
	bow = { "fig_bits", 4, 352, 230, 124, 1, 1 },
	clover = { "fig_bits", 812, 4, 150, 150, 1, 1 },
	coin = { "fig_bits", 4, 480, 112, 112, 8, 1 },
	coins = { "fig_bits", 118, 4, 104, 208, 1, 1 },
	comet_star = { "fig_bits", 4, 596, 230, 110, 1, 1 },
	flame = { "fig_bits", 4, 4, 110, 210, 1, 1 },
	frame = { "fig_bits", 238, 596, 130, 104, 1, 1 },
	glass = { "fig_bits", 556, 4, 100, 180, 1, 1 },
	ground = { "fig_bits", 484, 332, 128, 128, 4, 1 },
	hex = { "fig_bits", 238, 352, 132, 118, 1, 1 },
	moons = { "fig_bits", 4, 710, 108, 108, 8, 1 },
	note = { "fig_bits", 340, 4, 108, 200, 1, 1 },
	paw = { "fig_bits", 556, 188, 140, 140, 1, 1 },
	picket = { "fig_bits", 660, 4, 70, 180, 1, 1 },
	plane = { "fig_bits", 4, 218, 190, 130, 1, 1 },
	star = { "fig_bits", 226, 208, 140, 140, 1, 1 },
	tone = { "fig_bits", 734, 178, 118, 140, 2, 1 },
}
--[[/bits]]
for name, a in BITS do
	TierArt[name] = a
end
TierArt.heart = { "vfx_heart", 0, 0, 256, 256, 1, 1 }

local WORLDS = TierScene.Worlds
local fr, rnd, wave, ends, flash = TierScene.Math.fr, TierScene.Math.rnd, TierScene.Math.wave, TierScene.Math.ends, TierScene.Math.flash
local sin, cos, pi, floor, min, max, abs = math.sin, math.cos, math.pi, math.floor, math.min, math.max, math.abs
--[[figures]]
-- Plain Lua 5.1 between the marks. A figure is a world of TierScene's engine; its unit is about its own radius, from the
-- middle of the picture it stands behind (x right, y down). Pieces point up: ray() turns them outward.
local NONE = { 255, 255, 255, 0 } -- no light behind a pet: there is none
local RAD = pi / 180
local function ss(a, b, x)
	local q = min(1, max(0, (x - a) / (b - a)))
	return q * q * (3 - 2 * q)
end
local function figure(name, still, back)
	WORLDS["Fig" .. name] = { rank = 30, still = still, lit = NONE, back = back }
end
local function ray(deg, r) -- a place on the ray at deg (0 = straight up, clockwise), r from the middle, turned outward
	return r * sin(deg * RAD), -r * cos(deg * RAD), deg
end
-- the same figure, at a third of its strength where the card's words are: from d units up, down, right or left of its middle
local function worded(name, side, d)
	local key = "Fig" .. name .. side .. d
	if not WORLDS[key] then
		local w, back = WORLDS["Fig" .. name], {}
		local kx, ky = side == "Right" and 1 or side == "Left" and -1 or 0, side == "Down" and 1 or side == "Up" and -1 or 0
		for k, l in ipairs(w.back) do
			local c, move = {}, l.move
			for f, v in pairs(l) do
				c[f] = v
			end
			c.move = function(t, i)
				local x, y, r, a, s, n = move(t, i)
				return x, y, r, (a or 1) * (1 - 0.66 * ss(d - 0.1, d + 0.16, (x or l.x or 0) * kx + (y or l.y or 0) * ky)), s, n
			end
			back[k] = c
		end
		WORLDS[key] = { rank = w.rank, still = w.still, lit = NONE, back = back }
	end
	return key
end

-- Cash Pack: banknotes fanned like a peacock's tail, which it opens and closes
local function tail(n, half, r, late)
	return function(t, i)
		local at = (i / (n - 1) * 2 - 1) * half * (0.93 + 0.07 * wave(t, 5.2))
		return ray(at, r + 0.035 * wave(t, 2.6, -abs(i / (n - 1) - 0.5) - late))
	end
end
figure("Peacock", 1.3, {
	{ "note", w = 0.34, n = 9, move = tail(9, 108, 0.74, 0) },
	{ "note", w = 0.29, n = 8, move = tail(8, 96, 0.46, 0.2) },
})

-- Big Cash Pack: beams of coins make the sun, which turns, its beams growing in turn
figure("CoinSun", 1, {
	{ "glow", w = 2.6, c = { 255, 250, 200 }, move = function(t)
		return 0, 0, nil, 0.75 + 0.15 * wave(t, 3.1)
	end },
	{ "coins", w = 0.4, n = 10, move = function(t, i)
		return ray(i * 36 + t * 7, 0.74 + 0.05 * wave(t, 2.2, i / 2))
	end },
})

-- 2x Training: flames make a phoenix, whose wings beat
local FLAME = { { 84, 0.8 }, { 64, 1 }, { 44, 1.02 }, { 24, 0.92 }, { 4, 0.72 } } -- a wing's flames: degrees above the horizon, length
local function burn(side)
	return function(t, i)
		local f = FLAME[i + 1]
		local x, y, turn = ray(side * (90 - f[1] - 9 * wave(t, 2.4, -i * 0.05)), 0.3 + 0.3 * f[2])
		return x + side * 0.12, y + 0.08, turn, nil, f[2] * (1 + 0.05 * wave(t, 0.7, i * 0.3))
	end
end
figure("Phoenix", 0.6, {
	{ "flame", w = 0.3, n = 3, move = function(t, i)
		local x, y, turn = ray(180 + (i - 1) * 24 + 4 * wave(t, 2.4, 0.2), 0.62)
		return x, y, turn, nil, (i == 1 and 1.1 or 0.9) * (1 + 0.06 * wave(t, 0.8, i * 0.4))
	end },
	{ "flame", w = 0.36, n = 5, move = burn(1) },
	{ "flame", w = 0.36, n = 5, flip = true, move = burn(-1) },
})

-- 2x Luck: clovers make the arms of a pinwheel (five of them: four bent arms make a cross that must not be in a game)
figure("Pinwheel", 1, {
	{ "clover", w = 0.38, n = 15, move = function(t, i)
		local k = i % 3 -- on an arm, from the inside out
		local x, y = ray(floor(i / 3) * 72 + 15 * k + t * 12, 0.52 + 0.24 * k - 0.03 * k * k)
		return x, y, t * 12 + i * 40, nil, 1.1 - 0.13 * k
	end },
})

-- 2x Money: banknotes fly in a figure of eight
figure("Eight", 1, {
	{ "note", w = 0.2, n = 14, move = function(t, i)
		local q = (t / 13 + i / 14) * 2 * pi
		local x, y = 0.96 * sin(q), 0.92 * sin(q) * cos(q)
		return x, y, math.atan2(0.92 * cos(2 * q), 0.96 * cos(q)) / RAD + 90
	end },
})

-- Save All 3: paws walk along a heart, and the heart beats
local function pulse(t)
	local q = fr(t / 1.5)
	return 1 + 0.07 * max(0, sin(min(1, q / 0.22) * pi)) + 0.05 * max(0, sin(min(1, max(0, q - 0.24) / 0.2) * pi))
end
local HEART = {}
do
	local q, last, sum = {}, nil, 0
	for k = 0, 240 do
		local a = k / 240 * 2 * pi
		local x, y = 16 * sin(a) ^ 3 / 17, -(13 * cos(a) - 5 * cos(2 * a) - 2 * cos(3 * a) - cos(4 * a)) / 17 - 0.12
		sum = sum + (last and ((x - last[1]) ^ 2 + (y - last[2]) ^ 2) ^ 0.5 or 0)
		last = { x, y, sum }
		q[k + 1] = last
	end
	local j = 1
	for k = 0, 95 do -- 96 places at equal steps along it, and which way it goes there
		while q[j + 1][3] < k / 96 * sum do
			j = j + 1
		end
		local a, b = q[j], q[j + 1]
		HEART[k + 1] = { a[1], a[2], math.atan2(b[2] - a[2], b[1] - a[1]) / RAD + 90 }
	end
end
local function heart(u) -- the place at the share u of the way round, and which way it goes
	local q = fr(u) * 96
	local k = floor(q)
	local a, b = HEART[k + 1], HEART[(k + 1) % 96 + 1]
	local d = b[3] - a[3]
	d = d > 180 and d - 360 or d < -180 and d + 360 or d
	return a[1] + (b[1] - a[1]) * (q - k), a[2] + (b[2] - a[2]) * (q - k), a[3] + d * (q - k)
end
figure("Heart", 1, {
	{ "heart", w = 1.76, y = 0.09, a = 0.7, c = { 226, 34, 92 }, move = function(t)
		return nil, nil, nil, nil, pulse(t)
	end },
	{ "paw", w = 0.24, n = 14, c = { 255, 246, 238 }, move = function(t, i)
		local x, y, turn = heart(t / 26 + i / 14)
		local s = pulse(t)
		return 0.81 * x * s, 0.07 + 0.81 * y * s, turn, nil, s
	end },
})

-- Sky Event: bolts make a crown, and lightning runs over it
local function spike(side, n) -- from the middle one outward
	return function(t, i)
		local k = i + (n == 2 and 1 or 0)
		local hit = flash(t, 2.8, 0.3 + side * k * 0.13)
		return side * k * 0.45, 0.06 * k - 0.12 - 0.05 * hit, side * (14 * k - 8), nil, (1.2 - 0.1 * k) * (1 + 0.1 * hit)
	end
end
figure("Crown", 0.2, {
	{ "bolt", w = 0.36, n = 3, move = spike(1, 3) },
	{ "bolt", w = 0.36, n = 2, flip = true, move = spike(-1, 2) },
	{ "star", w = 0.2, c = { 255, 240, 150 }, n = 7, move = function(t, i)
		local k = i - 3
		return k * 0.25, 0.46 - 0.018 * k * k, 10 * wave(t, 3, i * 0.2), nil, 1 + 0.12 * wave(t, 2, i / 7)
	end },
})

-- Gifts, the most money: towers of coins, which spring up and land again
local TOWERS = { { -1.02, 2 }, { -0.7, 6 }, { 1.02, 3 }, { 0.68, 5 } } -- where one stands, how many coins high
figure("Towers", 0.65, {
	{ "coin", w = 0.46, n = 16, move = function(t, i)
		local s = 1
		while i >= TOWERS[s][2] do
			i, s = i - TOWERS[s][2], s + 1
		end
		return TOWERS[s][1], 0.34 - i * (0.078 + 0.075 * max(0, sin((t / 2.6 - s * 0.21) * 2 * pi)) ^ 2), -90, nil, nil, 3 -- a coin's narrow side, laid flat
	end },
})

-- Save All 3 (the hero): the same heart, wide enough for the three pets
figure("WideHeart", 1, {
	{ "paw", w = 0.36, n = 16, c = { 255, 246, 250 }, move = function(t, i)
		local x, y, turn = heart(t / 30 + i / 16)
		local s = pulse(t)
		return 1.66 * x * s, y * s, turn, nil, s
	end },
})

-- Starter Bundle (the hero): an arch of balloons over it all
local PARTY = { { 255, 214, 92 }, { 130, 214, 255 }, { 255, 255, 255 }, { 190, 150, 255 } }
local function balloons(k)
	return { "balloon", w = 0.42, c = PARTY[k], n = 4, move = function(t, i)
		local j = i * 4 + k - 1
		local q = (-90 + 12 * j + 1.2 * wave(t, 3.1, j * 0.13)) * RAD
		local r = 1 + 0.045 * (j % 2 == 0 and 1 or -1) + 0.02 * wave(t, 2.7, j * 0.21)
		return 1.68 * r * sin(q), 1 - 1.72 * r * cos(q), q / RAD * 0.4 + 5 * wave(t, 3.7, j * 0.17), nil, 0.9 + 0.2 * rnd(j + 3)
	end }
end
figure("Balloons", 1, { balloons(1), balloons(2), balloons(3), balloons(4) })

-- Gifts, money: a fountain of coins
figure("Fountain", 1, {
	{ "coin", w = 0.3, n = 16, move = function(t, i)
		local u, side = fr(t / 3 + floor(i / 4) / 4 + (i % 4 % 3 == 0 and 0 or 0.12)), (i % 4 - 1.5) / 1.5 -- four jets, two on each side
		return side * (0.1 + (abs(side) == 1 and 0.96 or 1.7) * u), -0.4 - 1.5 * u + (abs(side) == 1 and 2.5 or 2.7) * u * u, side * 60 * u, ends(u, 0.08), 0.8 + 0.4 * u, floor(t * 8 + i * 3) % 8
	end },
})
-- Gifts, more luck: clovers make a horseshoe, which swings as it hangs
figure("Horseshoe", 1, {
	{ "clover", w = 0.42, n = 13, move = function(t, i)
		local k = (i - 6) / 6 -- along it, -1 to 1; its ends turn in
		local x, y = ray(138 * k + 5 * wave(t, 4), 1 - 0.3 * max(0, abs(k) - 0.6))
		return x, y, 40 * k, nil, (1.04 - 0.14 * abs(k)) * (1 + 0.08 * max(0, sin((t / 2.4 - abs(k) * 0.5) * 2 * pi)) ^ 3)
	end },
})

-- The Wing Shop: each pair of wings stands before a figure made of what it is made of
figure("Paper", 1, { -- paper planes, nose to tail
	{ "plane", w = 0.44, n = 11, move = function(t, i)
		local x, y, turn = ray(t * 16 + i * 360 / 11, 1 + 0.05 * wave(t, 2.6, i * 0.27))
		return x, y, turn + 5 * wave(t, 2.6, i * 0.27 + 0.25)
	end },
})
figure("Bows", 1, { -- rainbows make a flower
	{ "bow", w = 0.74, n = 7, move = function(t, i)
		return ray(i * 360 / 7 + t * 8, 0.84 + 0.04 * wave(t, 3, i / 7))
	end },
})
figure("Bolts", 0.3, { -- bolts make a star, and one after the other strikes
	{ "bolt", w = 0.34, n = 11, move = function(t, i)
		local hit = flash(t, 2.2, fr(i * 4 / 11))
		local x, y, turn = ray(i * 360 / 11 + 2 * wave(t, 6), 0.92 + 0.1 * hit)
		return x, y, turn + 196, nil, 1 + 0.18 * hit
	end },
})
figure("Turbine", 1, { -- blades make a fan
	{ "blade", w = 0.5, n = 9, move = function(t, i)
		return ray(i * 40 + t * 34, 0.72)
	end },
})
figure("Moons", 1, { -- the moon's phases make a clock
	{ "moons", w = 0.36, n = 12, move = function(t, i)
		local x, y = ray(i * 30 + t * 5, 0.98)
		return x, y, 0, nil, 1 + 0.08 * wave(t, 4, i / 12), floor(i * 8 / 12 + 0.5) % 8
	end },
})
figure("Shower", 1, { -- shooting stars, all one way
	{ "comet_star", w = 0.62, c = { 255, 244, 190 }, n = 14, move = function(t, i)
		local u, lane = fr(t / 3.4 + i / 14 + 0.05 * rnd(i)), (i * 5 % 14) / 13 - 0.5 + 0.07 * rnd(i + 9)
		local x, y = 1.5 - 3 * u, -0.9 + 1.5 * u + lane * 2.2
		return x, y, 153, ends(u, 0.14), 0.7 + 0.5 * rnd(i + 4)
	end },
})
figure("Dragon", 1, { -- flames make a dragon that flies round
	{ "flame", w = 0.44, n = 15, move = function(t, i)
		local q = t * 50 - i * 17
		local r = 0.98 + 0.13 * sin(i * 0.95 - t * 3)
		local x, y, turn = ray(q, r)
		return x, y, turn + 62, nil, i == 0 and 1.3 or 1.12 - 0.055 * i
	end },
})
local BELT = { "planet_sea", "moon", "planet_rock" }
local function belt(k) -- little worlds make the ring of a planet
	return { BELT[k], w = 0.24, n = 5, move = function(t, i)
		local q = (t / 26 + (i * 3 + k) / 15) * 2 * pi
		local x, y = 1.26 * sin(q), 0.52 * cos(q)
		return x * 0.94 + y * 0.34, y * 0.94 - x * 0.34, t * 20, nil, 1 + 0.45 * cos(q)
	end }
end
figure("Belt", 1, { belt(1), belt(2), belt(3) })
local COMB = {} -- a honeycomb without its middle, from the inside out
for q = -2, 2 do
	for r = -2, 2 do
		local d = max(abs(q), abs(r), abs(q + r))
		if d == 1 or d == 2 and (q + r == 0 or q == 0 or r == 0 or abs(q) == 1 and abs(r) == 1) then
			COMB[#COMB + 1] = { q * 0.5, (r + q / 2) * 0.577, d }
		end
	end
end
table.sort(COMB, function(a, b)
	return a[3] == b[3] and a[1] + a[2] * 0.01 < b[1] + b[2] * 0.01 or a[3] < b[3]
end)
figure("Comb", 0.6, { -- shields make a honeycomb, and light runs out over it
	{ "hex", w = 0.64, c = { 255, 226, 130 }, n = #COMB, move = function(t, i)
		local c = COMB[i + 1]
		local hit = max(0, sin((t / 2.6 - ((c[1] ^ 2 + c[2] ^ 2) ^ 0.5) * 0.5) * 2 * pi)) ^ 3
		return c[1], c[2], 0, 0.62 + 0.38 * hit, 0.94 + 0.1 * hit
	end },
})
figure("Hole", 1, { -- stars fall into the hole, in two arms
	{ "comet_star", w = 0.6, c = { 236, 210, 255 }, n = 16, move = function(t, i)
		local u = fr(t / 9 + floor(i / 2) / 8)
		local x, y, turn = ray(i % 2 * 180 + 420 * u ^ 1.4, 1.3 - 1.05 * u)
		return x, y, turn + 20, ends(u, 0.12), 1.15 - 0.75 * u
	end },
})
local LYRE = { { 0.15, 1 }, { 0.5, 0.9 }, { 0.8, 0.66 }, { 0.94, 0.32 }, { 0.88, -0.04 }, { 0.74, -0.37 }, { 0.74, -0.71 }, { 1, -0.96 } } -- one horn, from its foot
figure("Lyre", 1, { -- notes make a lyre, and ring one after the other
	{ "tone", w = 0.3, c = { 255, 236, 170 }, n = 16, move = function(t, i)
		local p, s, k = LYRE[floor(i / 2) + 1], i % 2 == 0 and 1 or -1, floor(i / 2) / 8
		local ring = max(0, sin((t / 2 - k * 0.6) * 2 * pi)) ^ 3
		return s * p[1], p[2] - 0.06 * ring, s * 10 * wave(t, 2, k), nil, 1 + 0.28 * ring, i % 4 < 2 and 0 or 1
	end },
})
local STAIN = { { 255, 120, 150 }, { 255, 208, 90 }, { 120, 210, 255 }, { 170, 255, 170 } }
local function stain(k) -- panes make a rose window, and light goes round behind it
	return { "glass", w = 0.36, c = STAIN[k], n = 4, move = function(t, i)
		local j = i * 4 + k - 1
		local x, y, turn = ray(j * 22.5 + t * 4, j % 2 == 0 and 0.96 or 0.7)
		return x, y, turn, 0.8 + 0.2 * wave(t, 3, j / 16), j % 2 == 0 and 1 or 0.8
	end }
end
figure("Rose", 1, { stain(1), stain(2), stain(3), stain(4) })

-- Settings: a row's figure lies along it (the unit is the row's height) and does what the setting is about
figure("Tune", 1, { -- Music: notes ride a wave
	{ "tone", w = 0.44, n = 14, move = function(t, i)
		local u = fr(t / 26 + i / 14)
		local q = u * 6 * pi - t * 1.6
		return -4.6 + 9.2 * u, 0.2 * sin(q), 16 * cos(q), ends(u, 0.07), nil, i % 3 == 0 and 1 or 0
	end },
})
local function sound(side)
	return function(t, i)
		local u = fr(t / 3.2 + i / 7)
		return side * (0.25 + 4 * u), 0, 0, ends(u, 0.14), 0.45 + 0.75 * u
	end
end
figure("Waves", 1, { -- Sound Effects: waves of sound
	{ "arc", w = 0.36, n = 7, move = sound(1) },
	{ "arc", w = 0.36, n = 7, flip = true, move = sound(-1) },
})
local function gust(from)
	return function(t, i)
		local u = fr(t / 12 + (i * 2 + from) / 14)
		local q = (u * 3 - 0.25) * 2 * pi
		return -4.4 + 8.8 * u + 0.42 * cos(q), 0.28 * sin(q), 30 * sin(q), ends(u, 0.08), nil, floor(t * 7 + i * 3) % 8
	end
end
figure("Gust", 1, { -- Ambience: leaves in the curls of the wind
	{ "leaf0", w = 0.5, n = 7, move = gust(0) },
	{ "leaf1", w = 0.5, n = 7, move = gust(1) },
})
figure("Tracks", 5, { -- Pets of others, and the bars of the Pets window: somebody's paws go by, print after print
	{ "paw", w = 0.36, c = { 255, 240, 250 }, n = 14, move = function(t, i)
		local u = fr(t / 7 - i / 18)
		return -4.5 + i * 0.69, (i % 2 == 0 and -0.17 or 0.17), 84 + 12 * rnd(i), min(1, u / 0.05) * min(1, max(0, 1 - u) / 0.35), 1 + 0.3 * max(0, 1 - u / 0.06)
	end },
})
figure("Sizes", 1, { -- Pets Normal Size: a big one runs through the row
	{ "paw", w = 0.36, c = { 255, 240, 250 }, n = 12, move = function(t, i)
		return -4.2 + i * 0.76, 0, 8 * wave(t, 3, i * 0.2), nil, 1 + 1.1 * max(0, sin((t / 6 - i / 12) * 2 * pi)) ^ 5
	end },
})
figure("Fireworks", 1, { -- Rare Pet Alerts: stars burst
	{ "star", w = 0.3, c = { 255, 236, 140 }, n = 16, move = function(t, i)
		local k = floor(i / 8)
		local q = t / 1.9 + k * 0.5
		local u, at = fr(q), floor(q)
		local x, y = ray(i % 8 * 45 + 23 * k + at * 17, 0.12 + 0.88 * (1 - (1 - u) ^ 3))
		return 1.5 * x + (k - 0.5) * 1.6, 0.42 * y, t * 60, ends(u, 0.3), 1.15 - 0.6 * u
	end },
})
figure("Reel", 1, { -- Skip Pet Reveals: a film runs through, and skips
	{ "frame", w = 0.92, a = 0.85, n = 12, move = function(t, i)
		local q = t / 5
		local p = floor(q) * 5 + fr(q) * 1.6 + 3.4 * ss(0.62, 0.8, fr(q))
		return -5.3 + 0.9 * (i + 1 - fr(p)), 0, 0
	end },
})
figure("Shake", 0.3, { -- Camera Shake: a jagged line, which shakes
	{ "bolt", w = 0.36, n = 13, move = function(t, i)
		local e = max(0, sin(t * 1.7 - i * 0.12)) ^ 4
		return -4.3 + i * 0.72, 0.1 * e * sin(t * 37 + i * 2), (i % 2 == 0 and 38 or 4) + 9 * e * sin(t * 31 + i)
	end },
})
figure("Phases", 1, { -- Reduced Motion: the moon, which takes its time
	{ "moons", w = 0.62, n = 11, move = function(t, i)
		return -4.3 + i * 0.86, 0.04 * wave(t, 8, i / 11), 0, nil, nil, floor(i * 8 / 11 + 0.5) % 8
	end },
})
figure("Steer", 1, { -- Steering Speed: planes wind along
	{ "plane", w = 0.62, n = 10, move = function(t, i)
		local u = fr(t / 9 + i / 10)
		local q = u * 5 * pi
		return -4.6 + 9.2 * u, 0.24 * sin(q), 32 * cos(q), ends(u, 0.07)
	end },
})
figure("Plait", 1, { -- Invert Up and Down: where one goes up, the other goes down
	{ "plane", w = 0.52, n = 14, move = function(t, i)
		local s = i % 2 == 0 and 1 or -1
		local u = fr(t / 12 + floor(i / 2) / 7)
		local q = u * 4 * pi
		return -4.6 + 9.2 * u, s * 0.25 * sin(q), s * 26 * cos(q), ends(u, 0.07)
	end },
})
figure("Blink", 2, { -- Hide Buttons When Idle: they go out one by one, and come back
	{ "hex", w = 0.62, c = { 210, 236, 255 }, n = 13, move = function(t, i)
		local q = fr(t / 7) * 1.5 - i / 26
		local on = 1 - ss(0.2, 0.32, q) + ss(0.8, 0.92, q)
		return -4.3 + i * 0.71, i % 2 == 0 and -0.17 or 0.17, 0, 0.12 + 0.88 * on, 0.8 + 0.2 * on
	end },
})
figure("Sparks", 1, { -- Fewer Effects: most of the sparks go out
	{ "star", w = 0.4, c = { 214, 240, 255 }, n = 16, move = function(t, i)
		local on = i % 3 == 1 and 1 or 0.5 + 0.5 * cos(min(1, max(0, fr(t / 6) * 1.6 - 0.3)) * 2 * pi)
		return -4.3 + i * 0.57, 0.3 * sin(i * 2.4), t * 24 + i * 30, on, (0.7 + 0.6 * rnd(i)) * (0.4 + 0.6 * on)
	end },
})

-- Pets: a Common pet's card, over its sky
figure("Skein", 1, { -- gulls in a V, each beating its wings after the one ahead of it
	{ "gull", w = 0.46, n = 11, move = function(t, i)
		local k, side = floor((i + 1) / 2), i % 2 * 2 - 1
		return 0.95 - 0.36 * k + 0.1 * wave(t, 7), side * k * (0.15 + 0.02 * wave(t, 5)) + 0.05 * wave(t, 3.2, k * 0.12), -4, nil, 1 - 0.05 * k, floor(t * 9 - k * 1.5) % 8
	end },
})

-- Pets: the two questions; both figures fade towards the words in their middle
figure("Vortex", 1, { -- delete: paws whirl away
	{ "paw", w = 0.3, c = { 255, 226, 240 }, n = 15, move = function(t, i)
		local u = fr(t / 8 + floor(i / 3) / 5)
		local x, y, turn = ray(i % 3 * 120 + 260 * u ^ 1.3, 1.45 - 1.15 * u)
		return 1.3 * x, y, turn + 110, ends(u, 0.12) * (1 - 0.8 * u), 1.15 - 0.6 * u
	end },
})
figure("Merge", 1, { -- merge: three trails of paws meet
	{ "paw", w = 0.32, c = { 255, 240, 250 }, n = 15, move = function(t, i)
		local u, side = fr(t / 7 + floor(i / 3) / 5), i % 3 * 120
		local x, y = ray(side, 1.5 - 1.2 * u)
		local q = (floor(i / 3) % 2 == 0 and 0.13 or -0.13) -- left foot, right foot
		return 1.3 * x + q * cos(side * RAD), y + q * sin(side * RAD), side + 180, ends(u, 0.1) * (1 - 0.7 * u), 1
	end },
})

-- Pet Index: what a section's book pays
figure("Corral", 1, { -- a pen: pickets make its fence, which turns
	{ "picket", w = 0.24, n = 16, move = function(t, i)
		local q = (t / 24 + i / 16) * 2 * pi
		return 1.12 * sin(q), 0.16 - 0.4 * cos(q), 0, 0.72 - 0.28 * cos(q), 1 - 0.22 * cos(q)
	end },
})
figure("Dash", 1, { -- speed: stars shoot past
	{ "comet_star", w = 0.62, c = { 190, 240, 255 }, n = 12, move = function(t, i)
		local lane = i % 6 -- two in each, and each lane at its own speed
		local u = fr(t / (1.5 + 0.8 * rnd(lane)) + floor(i / 6) / 2 + lane * 0.37)
		return -1.7 + 3.4 * u, -0.72 + 1.44 * lane / 5, 0, ends(u, 0.15), 0.7 + 0.5 * rnd(i + 2)
	end },
})

-- The Workshop's Tailwind: feathers in a whirl
figure("Tailwind", 1, {
	{ "feather", w = 0.95, n = 12, move = function(t, i)
		local x, y, turn = ray(i * 30 + t * 14, 0.92 + 0.05 * wave(t, 2.6, i / 4))
		return x, y, turn - 35, nil, nil, 2
	end },
})
--[[/figures]]

-- behind each pair of wings, by tier: what the wings are made of
Figures.WINGS = { "Paper", "Bows", "Bolts", "Turbine", "Moons", "Shower", "Dragon", "Belt", "Comb", "Hole", "Lyre", "Rose" }

-- Stands a figure behind a picture. art = the cut layer it is drawn in (Kit.face's second return); w, h = that layer in px;
-- x, y = the figure's middle and size = its unit in heights of the layer, as shares; words = { side, share }: the card's
-- words lie "Up", "Down", "Right" or "Left" of that share, and the figure is weaker there; tone = a deeper colour that it lifts
-- off. It is one of TierScene's scenes: it stands still under Reduced Motion and costs nothing while it is off the screen.
function Figures.Mount(art, name, o)
	local w, h = o.W, o.H
	local unit = o.Size * h
	local x, y = o.X or 0.5, o.Y or 0.5
	local z = o.ZIndex or art.ZIndex
	if o.Tone then
		local glow = Instance.new("ImageLabel")
		glow.Name = "Ground"
		glow.AnchorPoint = Vector2.new(0.5, 0.5)
		glow.BackgroundTransparency = 1
		glow.Image = UITheme.image("vfx_glow") or ""
		glow.ImageColor3, glow.ImageTransparency = o.Tone, 0.3
		glow.Position, glow.Size = UDim2.fromScale(x, y), UDim2.fromScale(3.4 * unit / w, 3.4 * unit / h)
		glow.ZIndex = z
		glow.Parent = art
	end
	local key = "Fig" .. name
	if o.Words then
		local side, at = o.Words[1], o.Words[2]
		local px = if side == "Down" then (at - y) * h elseif side == "Up" then (y - at) * h elseif side == "Right" then (at - x) * w else (x - at) * w
		key = worded(name, side, floor(px / unit * 20 + 0.5) / 20)
	end
	return TierScene.Mount(art, key, { Level = 2, Focus = Vector2.new(x, y), ZIndex = z, Scale = unit / (if w > h then max(h, w * 0.8) else w) })
end

-- shows one piece, lying still, in an ImageLabel; n = which of its pictures, from 0
function Figures.Cut(im, name, n)
	local a = TierArt[name]
	im.Image = UITheme.image(a[1]) or ""
	im.ImageRectOffset, im.ImageRectSize = Vector2.new(a[2] + n * a[4] + 1, a[3] + 1), Vector2.new(a[4] - 2, a[5] - 2)
end

return Figures
