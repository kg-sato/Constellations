--!nocheck
-- PopScene (owner, 2026-12-22: "make sure no backgrounds are stale solids, always have some creative direction"): the painted
-- air behind CineUI's reward scene and inside its tiles. TierScene's engine draws and moves it: one clock, and one still under
-- Reduced Motion.
--   PopScene.Sky(frame, color)   behind the whole scene: evening over a sea of block clouds, temples on their islands, the gift's own
--                                light in the middle, its rays in the first reward's colour
--   PopScene.Light(k, now)       how strongly that light and its rays shine, 0 to 1
--   PopScene.Tile(card, color, picture, corner)   inside a turned tile: the reward's picture drifts by in rows, light turns
--                                behind the large one, clouds pass at the foot
-- Both return TierScene's scene; its Frame is a CanvasGroup, so it fades as one.
local TierArt = require(script.Parent:WaitForChild("TierArt"))
local TierScene = require(script.Parent:WaitForChild("TierScene"))
require(script.Parent:WaitForChild("WindowScene")) -- it adds the islands to TierArt
local UITheme = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))

local PopScene = {}

TierArt.pop_bank = { "ui_cloud_bank", 0, 0, 1024, 256, 1, 1 }

local WORLDS = TierScene.Worlds
local fr, rnd, wave, ends = TierScene.Math.fr, TierScene.Math.rnd, TierScene.Math.wave, TierScene.Math.ends
local sin, cos, floor = math.sin, math.cos, math.floor
-- plain Lua 5.1 between the marks, as in WindowScene: the offline previewers of tools/art run it
--[[scenes]]
local NONE = { 255, 255, 255, 0 } -- no light behind a pet: there is none
local FAR, NEAR = { 150, 132, 232 }, { 240, 214, 255 }

-- how strongly the gift shines: a little while the box is shut, more each time it strains, and all of it when it bursts
local LIGHT = { now = 1, goal = 1, t = 0 }
local function shine(t)
	local dt = t - LIGHT.t
	if dt > 0 and dt < 1 then
		LIGHT.now = LIGHT.now + (LIGHT.goal - LIGHT.now) * (1 - math.exp(-14 * dt))
	end
	LIGHT.t = t
	return LIGHT.now
end

local function mix(c, k, d)
	return { c[1] + (d[1] - c[1]) * k, c[2] + (d[2] - c[2]) * k, c[3] + (d[3] - c[3]) * k }
end
local function by(art, w, c, y, secs, from, n, bob) -- it sails past to the left, or (secs < 0) to the right, and rises and sinks a little
	return { art, w = w, c = c, n = n, move = function(t, i)
		return 1 - 2 * fr(t / secs + from + i / n), y + bob * wave(t, 6 + from * 5, i / n)
	end }
end
local function hover(art, w, c, x, y, p) -- it hangs in the air at one side: the middle is the gift's
	return { art, w = w, c = c, move = function(t)
		return x + 0.02 * wave(t, 3 * p), y + 0.016 * wave(t, p, x)
	end }
end
local function sea(c, y, secs, w, dip) -- a row of the sea of clouds, two pictures long
	return { "pop_bank", w = w, c = c, n = 2, move = function(t, i)
		return w * (1 - 2 * fr(t / secs + i / 2)), y + dip * wave(t, 5 + y * 9, y)
	end }
end
local function sky(c)
	local rose = mix(c, 0.86, { 255, 156, 226 }) -- (gold rays over the violet night mixed to olive: they only make it lighter, violet to rose, gold in the middle alone)
	return { rank = 60, still = 3, lit = NONE,
		cam = function(t)
			return 0.006 * wave(t, 9), 0.008 * wave(t, 7, 0.2), 1.04
		end,
		back = {
			{ cover = "sky_celestial", at = 0.5 },
			{ "stars", w = 1.3, a = 0.7, move = function(t)
				return 0, -0.1 + 0.02 * wave(t, 30)
			end },
			{ "glow", w = 2.4, c = { 214, 112, 255 }, move = function(t)
				return 0, 0.05, nil, (0.7 + 0.06 * wave(t, 2.6)) * (0.35 + 0.65 * shine(t))
			end },
			{ "rays", w = 2.2, y = 0.035, a = 0.5, c = rose, move = function(t)
				return nil, nil, t * 7, shine(t)
			end },
			{ "rays", w = 1.5, y = 0.035, a = 0.45, c = { 255, 206, 236 }, move = function(t)
				return nil, nil, -t * 11, shine(t)
			end },
			{ "glow", w = 1.25, c = { 255, 176, 186 }, move = function(t)
				return 0, 0.05, nil, 0.8 * shine(t)
			end },
			{ "glow", w = 0.7, c = { 255, 226, 150 }, move = function(t)
				return 0, 0.05, nil, (0.86 + 0.06 * wave(t, 2.6)) * shine(t)
			end },
			by("cloud_mid", 0.24, FAR, -0.15, 90, 0.1, 2, 0.006),
			hover("pets_home", 0.07, { 206, 190, 250 }, -0.4, -0.13, 7), -- (over the row of the cards: behind it one saw only its waterfall)
			sea(FAR, 0.2, 60, 1.5, 0.006),
			by("cloud_mid", 0.36, { 214, 194, 255 }, -0.24, -52, 0.3, 2, 0.008),
			hover("pets_home", 0.12, { 250, 236, 255 }, 0.42, -0.125, 5),
			sea({ 200, 172, 250 }, 0.27, -44, 1.7, 0.008),
			sea(NEAR, 0.36, 30, 2, 0.01),
			{ "feather", w = 0.13, n = 4, move = function(t, i)
				local q = fr(t / (7 + 2 * rnd(i)) + i * 0.25)
				local s = q * 15 + i
				return -0.5 + 0.33 * i + 0.05 * sin(s), -0.45 + 0.95 * q, 26 * cos(s), nil, 0.7 + 0.5 * rnd(i + 3), floor(2.5 + 2.4 * sin(s + 0.6))
			end },
			{ "glint", w = 0.05, c = { 255, 240, 180 }, n = 12, move = function(t, i) -- gold dust in the light
				local q = fr(t / (3.4 + 1.6 * rnd(i)) + rnd(i + 1))
				return -0.55 + 1.1 * rnd(i + 4) + 0.02 * sin(t * 2 + i), 0.34 - 0.75 * q, 0, ends(q, 0.2) * (0.6 + 0.4 * sin(t * 6 + i * 2)), 0.6 + 0.9 * rnd(i + 9)
			end },
		} }
end
local function tile(c, art)
	local pale = mix(c, 0.7, { 255, 255, 255 })
	return { rank = 60, still = 2, lit = NONE,
		back = {
			{ cover = "sky_common", c = pale, a = 0.3, at = 0.2 }, -- thin, over the tile's own colour: tinted itself, a blue sky goes brown
			{ "rays", w = 1.5, x = -0.46, a = 0.75, c = pale, move = function(t)
				return nil, nil, t * 14
			end },
			{ tile = art, p = 0.24, a = 0.2, move = function(t)
				return t / 9, -t / 9
			end },
			{ "cloud_near", w = 0.62, c = pale, a = 0.9, n = 2, move = function(t, i)
				return 0.95 - 1.9 * fr(t / 9 + i / 2), 0.26 + 0.01 * wave(t, 3, i / 2)
			end },
			{ "glint", w = 0.12, n = 4, move = function(t, i)
				local p = 1.7 + 0.8 * rnd(i)
				local q, s = fr(t / p + rnd(i + 2)), floor(t / p + rnd(i + 2))
				return -0.5 + rnd(i * 3 + s), -0.17 + 0.3 * rnd(i * 5 + s + 1), t * 30, ends(q, 0.4), 0.6 + 0.6 * rnd(i + s)
			end },
		} }
end
--[[/scenes]]

local function rgb(c)
	return { c.R * 255, c.G * 255, c.B * 255 }
end

local function mount(frame, key, world, corner)
	WORLDS[key] = WORLDS[key] or world
	return TierScene.Mount(frame, key, { Group = true, Corner = corner, Level = 3, Focus = Vector2.new(0.5, 0.5), ZIndex = 0 })
end

function PopScene.Sky(frame, color)
	local s = mount(frame, "PopSky" .. color:ToHex(), sky(rgb(color)), 0)
	s.Frame.BackgroundColor3, s.Frame.BackgroundTransparency = Color3.fromRGB(38, 28, 92), 0 -- until its pictures are there
	return s
end

function PopScene.Light(k, now) -- 0 = dark, 1 = all of it; now = without the short swell
	LIGHT.goal = k
	if now then
		LIGHT.now = k
	end
end

function PopScene.Tile(card, color, picture, corner)
	local id = UITheme.AssetIds[picture] and picture or UITheme.IconAlias[picture] -- the icons share pictures
	local art = "pop_" .. tostring(id)
	if not (id and UITheme.image(id)) then
		art = "pop_feather"
		id = "vfx_feather"
	end
	TierArt[art] = TierArt[art] or { id, 0, 0, 256, 256, 1, 1 }
	local s = mount(card, "PopTile" .. art .. color:ToHex(), tile(rgb(color), art), corner)
	s.Frame.BackgroundColor3, s.Frame.BackgroundTransparency = color, 0 -- the tile's own colour, under the thin sky
	return s
end

-- the pictures no window fetches (WindowScene has the others) are there before the first reward: asked with the label itself.
-- Those that are hardly ever on screen left the memory again and came late, so a tiny label keeps each of them there.
local KEEP = { ui_cloud_bank = true, icon_chest = true, icon_gift = true, icon_daily = true, icon_potion = true, icon_luck = true }
task.delay(12, function()
	local keep = Instance.new("ScreenGui")
	keep.Name, keep.ResetOnSpawn = "PopKeep", false
	keep.Parent = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
	for _, name in { "tier_stars", "tier_fire", "ui_cloud_a", "ui_cloud_b", "ui_cloud_bank", "icon_chest", "icon_gift", "icon_daily", "icon_potion", "icon_luck" } do
		local im = Instance.new("ImageLabel")
		im.Image = UITheme.image(name) or ""
		pcall(function()
			game:GetService("ContentProvider"):PreloadAsync({ im })
		end)
		if KEEP[name] then
			im.AnchorPoint, im.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.001, 0.001)
			im.Size, im.ImageTransparency, im.BackgroundTransparency, im.Parent = UDim2.fromScale(0.002, 0.002), 0.98, 1, keep
		else
			im:Destroy()
		end
	end
end)

return PopScene
