--!nocheck
-- Figures: what moves behind the picture of a card.
--   Figures.Ground  the quiet ground of every card outside the Shop (owner, evening of 2026-12-22: "keep it more simple and
--                   traditional for the animated backgrounds, make sure that it doesnt steal from the limelight of the pets but
--                   its not poor quality aswell"): a pool of light, broad soft beams, one small sign in rows, all of one hue
--   Figures.Mount   the pale figures behind the Shop's bundles, each built out of many of one small thing ("the subtleness of the
--                   shop ... was really well made"), and the feathers behind the Workshop's Tailwind
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local Kit = require(script.Parent:WaitForChild("ScreenKit"))
local TierArt = require(script.Parent:WaitForChild("TierArt"))
local TierScene = require(script.Parent:WaitForChild("TierScene"))

local Figures = {}

--[[bits]]
local BITS = {
	balloon = { "fig_shop", 128, 4, 88, 112, 1, 1 },
	clover = { "fig_shop", 4, 4, 120, 120, 1, 1 },
	plane = { "fig_shop", 4, 128, 152, 104, 1, 1 },
}
--[[/bits]]
for name, a in BITS do
	TierArt[name] = a
end

local WORLDS = TierScene.Worlds
local fr, rnd, wave = TierScene.Math.fr, TierScene.Math.rnd, TierScene.Math.wave
local sin, cos, pi, floor, min, max = math.sin, math.cos, math.pi, math.floor, math.min, math.max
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
-- the same figure, all but gone where the card's words are: from d units left of its middle
local function worded(name, d)
	local key = "Fig" .. name .. "Left" .. d
	if not WORLDS[key] then
		local w, back = WORLDS["Fig" .. name], {}
		for k, l in ipairs(w.back) do
			local c, move = {}, l.move
			for f, v in pairs(l) do
				c[f] = v
			end
			c.move = function(t, i)
				local x, y, r, a, s, n = move(t, i)
				return x, y, r, (a or 1) * (1 - 0.92 * ss(d - 0.1, d + 0.16, -(x or l.x or 0))), s, n
			end
			back[k] = c
		end
		WORLDS[key] = { rank = w.rank, still = w.still, lit = NONE, back = back }
	end
	return key
end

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

-- Explorer Bundle (the hero): paper planes, nose to tail
figure("Paper", 1, {
	{ "plane", w = 0.44, n = 11, move = function(t, i)
		local x, y, turn = ray(t * 16 + i * 360 / 11, 1 + 0.05 * wave(t, 2.6, i * 0.27))
		return x, y, turn + 5 * wave(t, 2.6, i * 0.27 + 0.25)
	end },
})

-- The Workshop's Tailwind: faint rows of feathers drift up past its picture, each row in the next one's place after 10 s
figure("Tailwind", 1, {
	{ "feather", w = 0.6, n = 16, a = 0.3, move = function(t, i)
		local row, u = floor(i / 4), fr(t / 10)
		return 3 * fr((i % 4 + 0.5 * (row + u)) / 4) - 1.5, 1.5 - 0.75 * (row + u), -20, nil, nil, 2
	end },
})
--[[/figures]]

-- The quiet ground of a card, over the card's own two colours. art = the cut layer it is drawn in (Kit.artLayer, or
-- RewardFx.group); o: W, H = that layer in px, or its proportions; X, Y = the middle of the card's picture, as shares;
-- Light = a pale tint of the card's colour and Deep = its darkest; Sign = the picture that repeats (pat_*, or vfx_feather, one
-- to a tile); T = a tile's size in short sides of the layer, which W, H as proportions need; Beams = how strong the beams are,
-- 0 for none. The signs drift a tile on the diagonal in 10 s, the beams take 48 s to go round, and under Reduced Motion both
-- stand. Returns the beams.
function Figures.Ground(art, o)
	local at = UDim2.fromScale(o.X or 0.5, o.Y or 0.5)
	UITheme.glow(art, at, UDim2.fromScale(1.3, 1.3), o.Light, 0.5)
	local beams = nil
	if o.Beams ~= 0 then
		beams = UITheme.rays(art, { Color = o.Light, Alpha = o.Beams or 0.16, Size = 2.4, Position = at, Spin = 48 })
		if beams then
			beams.Image = UITheme.image("ray_soft") or beams.Image
		end
	end
	if o.Sign then
		local short = min(o.W, o.H)
		Kit.featherTile(art, o.W, o.H, if o.T then o.T * short else max(40, (if o.Sign == "vfx_feather" then 0.26 else 0.33) * short), o.Sign, 0.8)
	end
	local edge = UITheme.innerShade(art, 0.2)
	if edge and o.Deep then
		edge.ImageColor3 = o.Deep
	end
	return beams
end

-- Stands a figure behind a picture. art = the cut layer it is drawn in (Kit.face's second return); w, h = that layer in px;
-- x, y = the figure's middle and size = its unit in heights of the layer, as shares; left = the card's
-- words lie left of that share, and the figure is all but gone there; tone = a deeper colour that it lifts off. It is one of TierScene's scenes: it stands still under Reduced Motion and costs nothing while it is off the screen.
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
	if o.Left then
		key = worded(name, floor((x - o.Left) * w / unit * 20 + 0.5) / 20)
	end
	return TierScene.Mount(art, key, { Level = 2, Focus = Vector2.new(x, y), ZIndex = z, Scale = unit / (if w > h then max(h, w * 0.8) else w) })
end

return Figures
